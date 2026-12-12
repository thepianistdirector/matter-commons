from copy import deepcopy

import pytest

from matter_commons.organizer import example
from matter_commons.studio import calculate


@pytest.fixture
def request_data():
    return dict(design=example(), material="Cork", quantities=[1, 50], offers=[
        {"shop": "A", "material": "Cork", "available": False},
        {"shop": "B", "material": "PLA", "available": True,
         "width_tolerance_mm": "0.9", "setup_cents": 500, "set_cents": 400},
        {"shop": "C", "material": "PETG", "available": True,
         "width_tolerance_mm": "0.2", "setup_cents": 1000, "set_cents": 200},
    ])


def test_rejected_offer_needs_explicit_substitution(request_data):
    job = request_data
    saved = deepcopy(job)
    result = calculate("quote.draft", **job)
    assert not result["ok"] and result["selected"] is None
    a, b, c = result["options"]
    assert a["reason"] == "UNAVAILABLE" and b["reason"] == "FIT-01"
    assert c["requires_substitution"] and c["fit"]["gap_mm"] == "0.6"
    assert c["total_cents"] == [1200, 11000]
    assert job == saved
    assert not calculate("quote.draft", **job, choose="B")["ok"]
    approved = calculate("quote.draft", **job, choose="C")
    assert approved["ok"] and approved["selected"]["material"] == "PETG"
    assert approved["status"] == "draft" and approved["transmission"] == "disabled"


def test_cannot_bypass_the_base_fit_or_change_tolerances_silently(request_data):
    job = request_data
    job["design"]["insert"]["width"] = "79.8"
    job["offers"][2]["width_tolerance_mm"] = "0.01"
    result = calculate("quote.draft", **job, choose="C")
    assert not result["ok"]


@pytest.mark.parametrize("bad", [[True], [0], [2, 2], [-1], [1.1], []])
def test_quantities(request_data, bad):
    request_data["quantities"] = bad
    with pytest.raises(ValueError):
        calculate("quote.draft", **request_data)


def test_no_ambiguous_or_executable_fields(request_data):
    for value in ["=bad", "B", "a,b", " A"]:
        request_data["offers"][0]["shop"] = value
        with pytest.raises(ValueError):
            calculate("quote.draft", **request_data)


def test_draft_documents_do_not_leak_competing_offers(request_data):
    from matter_commons.quotes import documents

    with pytest.raises(ValueError):
        documents(calculate("quote.draft", **request_data))
    files = documents(calculate("quote.draft", **request_data, choose="C"))
    assert b"1, 50 sets" in files["request.md"]
    assert b"PETG" in files["materials.csv"] and b"PLA" not in files["materials.csv"]
    assert b"11000" not in files["request.md"]


def test_document_distinguishes_shop_and_effective_tolerances(request_data):
    from matter_commons.quotes import documents

    request_data["design"]["tray"]["tolerance"] = "0.4"
    request_data["offers"][2]["width_tolerance_mm"] = "0.1"
    proposal = calculate("quote.draft", **request_data, choose="C")
    text = documents(proposal)["request.md"].decode()
    assert "Shop assumption ±0.1 mm" in text
    assert "tray ±0.4 mm" in text and "insert ±0.2 mm" in text


def test_impossible_offer_does_not_hide_valid_alternatives(request_data):
    request_data["offers"][1]["width_tolerance_mm"] = "80"
    result = calculate("quote.draft", **request_data, choose="C")
    assert result["ok"] and result["options"][1]["reason"] == "INVALID_TOLERANCE"


def test_width_without_interior_cannot_be_selected(request_data):
    request_data["design"]["insert"]["width"] = "3.7"
    result = calculate("quote.draft", **request_data, choose="C")
    assert not result["ok"] and result["options"][2]["reason"] == "ASM-SECTION"


@pytest.fixture
def east():
    import json
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "examples/studio/offers.json"
    return calculate("quote.draft", **json.loads(path.read_bytes()), choose="East")


@pytest.mark.parametrize("replacement", ["West", "South", "North"])
def test_documents_reject_replaced_selection(east, replacement):
    from matter_commons.quotes import documents

    options = {offer["shop"]: offer for offer in east["options"]}
    assert options["West"]["fit"]["gap_mm"] == "-0.3"
    east["selected"] = options[replacement]
    with pytest.raises(ValueError):
        documents(east)


@pytest.mark.parametrize("change", ["fit", "tolerance", "revision", "quantity", "stock"])
def test_documents_recheck_the_selected_scenario(east, change):
    import json
    from matter_commons.quotes import documents

    assert documents(json.loads(json.dumps(east))) == documents(east)
    selected = east["selected"]
    if change == "fit":
        selected["fit"]["design"]["insert"]["width"] = "79.9"
    elif change == "tolerance":
        selected["width_tolerance_mm"] = "0.9"
    elif change == "revision":
        east["revision"] = "0" * 64
    elif change == "quantity":
        east["quantities"][0] = 3
    else:
        selected["available"] = False
    with pytest.raises(ValueError):
        documents(east)
