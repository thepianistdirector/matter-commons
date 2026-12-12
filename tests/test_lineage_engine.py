import json
from decimal import Decimal
from pathlib import Path

import pytest

from matter_commons.lineage import evaluate
from matter_commons.units import Quantity, Tolerance, UnitError


@pytest.fixture
def reference():
    root = Path(__file__).resolve().parents[1] / "specs/env-sensor-v1"
    graph = json.loads((root / "lineage.json").read_text())
    spec = json.loads((root / "spec.json").read_text())
    return graph, {r["id"] for r in spec["requirements"] if r["status"] != "unresolved"}


@pytest.mark.parametrize("minus,plus,expected", [
    (1, 1, (9, 11)), (0, 1, (10, 11)), (1, 0, (9, 10))
])
def test_bounds(minus, plus, expected):
    limits = Tolerance(minus, plus).bounds(Quantity(10, "mm"))
    assert tuple(q.value for q in limits) == expected


@pytest.mark.parametrize("value", [-1, True, None, float("nan"), float("inf"), "3"])
def test_bad_tolerance(value):
    with pytest.raises(UnitError):
        Tolerance(0, value)


def test_reference_and_conflict(reference):
    graph, requirements = reference
    original = json.dumps(graph)
    checked = evaluate(graph, requirements)
    assert checked.ok and len(checked.checks) == 2
    assert json.dumps(graph) == original
    assert {p["artifact"] for p in graph["parameters"].values()} >= {"board", "enclosure", "bom"}
    graph["parameters"]["board_length"]["value"] += 2
    failed = evaluate(graph, requirements)
    assert not failed.ok
    assert [e.code for e in failed.errors] == ["CLEARANCE_CONFLICT"]
    assert failed.errors[0].source == "REQ-ENV-003"
    assert failed.checks[0].margin < 0
    assert failed.checks[1].margin > 0


@pytest.mark.parametrize("key,value,code", [
    ("source", "", "ORPHAN"),
    ("source", "REQ-ENV-999", "ORPHAN"),
    ("frame", "nowhere", "UNKNOWN_FRAME"),
    ("unit", "in", "UNIT_MISMATCH"),
    ("unit", "V", "UNIT_MISMATCH"),
    ("unit", "mystery", "INVALID_QUANTITY"),
    ("value", True, "INVALID_QUANTITY"),
    ("plus", -1, "INVALID_QUANTITY"),
])
def test_bad_parameter(reference, key, value, code):
    graph, requirements = reference
    graph["parameters"]["board_length"][key] = value
    issue = evaluate(graph, requirements).errors[0]
    assert issue.code == code and "board_length" in issue.path


def test_assumptions_and_unknown_sources(reference):
    graph, requirements = reference
    graph["parameters"]["board_length"]["source"] = "ASM-EXAMPLE"
    assert not evaluate(graph, requirements).ok
    graph["assumptions"]["ASM-EXAMPLE"] = "Example length for comparison"
    assert evaluate(graph, requirements).ok
    graph["assumptions"]["ASM-EXAMPLE"] = " "
    assert not evaluate(graph, requirements).ok


def test_limits_and_exact_contact(reference):
    graph, requirements = reference
    p = graph["parameters"]
    for key in ["outer_length", "wall", "board_length"]:
        p[key].update(plus=0, minus=0)
    p["board_length"]["value"] = 86
    assert evaluate(graph, requirements).checks[0].margin == Decimal("0")
    p["board_length"]["plus"] = 0.02
    assert evaluate(graph, requirements).checks[0].margin == Decimal("-0.01")
    del p["wall"]
    assert evaluate(graph, requirements).errors[0].code == "UNKNOWN_PARAMETER"


def test_no_implicit_frame_change_or_missing_tolerance_evidence(reference):
    graph, requirements = reference
    p = graph["parameters"]["board_length"]
    p["frame"] = "board"
    assert evaluate(graph, requirements).errors[0].code == "FRAME_MISMATCH"
    p["frame"] = "enclosure"
    del graph["assumptions"]["ASM-ENV-001"]
    assert evaluate(graph, requirements).errors[0].code == "ORPHAN"


def test_misspelled_wall_must_not_silently_switch_to_full_gap(reference):
    graph, requirements = reference
    rule = graph["clearances"]["length"]
    rule["walls"] = rule.pop("wall")
    assert evaluate(graph, requirements).errors[0].code == "INVALID_RULE"


@pytest.mark.parametrize("key", ["clearance", None, "unexpected"])
def test_missing_or_unknown_collection_cannot_skip_fit(reference, key):
    graph, requirements = reference
    graph["parameters"]["board_length"]["value"] = 86
    assert not evaluate(graph, requirements).ok
    if key != "unexpected":
        graph.pop("clearances")
    if key:
        graph[key] = {}
    report = evaluate(graph, requirements)
    assert not report.ok and report.errors[0].code == "INVALID_GRAPH"


def test_only_explicit_empty_rules_select_lineage_only(reference):
    graph, requirements = reference
    graph["clearances"] = {}
    result = evaluate(graph, requirements)
    assert result.ok and not result.checks


def test_embedded_decimal_context_cannot_change_margin(reference):
    from decimal import localcontext

    graph, requirements = reference
    graph["parameters"]["board_length"]["value"] = Decimal("85.551")
    expected = evaluate(graph, requirements)
    assert not expected.ok
    for precision in (3, 4, 28, 64):
        with localcontext() as context:
            context.prec = precision
            current = evaluate(graph, requirements)
            assert current == expected
            assert current.checks[0].margin == Decimal("-0.0005")
            assert context.prec == precision


def test_unresolved_reference_is_not_an_approved_source(reference):
    graph, requirements = reference
    graph["parameters"]["board_length"]["source"] = "REQ-ENV-010"
    assert evaluate(graph, requirements).errors[0].code == "ORPHAN"


def test_misspelled_tolerance_provenance_cannot_disappear(reference):
    graph, requirements = reference
    board = graph["parameters"]["board_length"]
    del board["toleranceSource"]
    board["tolerance_source"] = "ASM-UNKNOWN"
    report = evaluate(graph, requirements)
    assert not report.ok and not report.checks
    assert report.errors[0].code == "INVALID_PARAMETER"
    assert report.errors[0].path == "parameters.board_length"


@pytest.mark.parametrize("opening,insert", [(10**50 - 1, 0), (Decimal("1e30"), Decimal("1e-25"))])
def test_unrepresentable_clearance_is_a_diagnostic(reference, opening, insert):
    graph, requirements = reference
    for key, value in (("outer_length", opening), ("board_length", insert),
                       ("wall", 0), ("minimum_gap", 0)):
        graph["parameters"][key].update(value=value, minus=0, plus=0)
    result = evaluate(graph, requirements)
    assert not result.ok
    assert result.errors[0].code == "INVALID_QUANTITY"
    assert result.errors[0].path == "clearances.length"
    assert all(check.name != "length" for check in result.checks)
