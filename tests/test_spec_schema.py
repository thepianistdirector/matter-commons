import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from matter_commons.spec_validator import validate_spec_data

ROOT = Path(__file__).resolve().parents[1] / "specs"


@pytest.fixture
def schema():
    data = json.loads((ROOT / "schema/spec.schema.json").read_text())
    Draft202012Validator.check_schema(data)
    return Draft202012Validator(data)


@pytest.fixture
def spec():
    return json.loads((ROOT / "env-sensor-v1/spec.json").read_text())


def test_reference(schema, spec):
    schema.validate(spec)
    assert validate_spec_data(spec).ok


@pytest.mark.parametrize("fault", ["check", "evidence", "rationale", "unit", "bound", "scope"])
def test_rejections(schema, spec, fault):
    req = spec["requirements"][0]
    if fault == "check":
        del req["check"]
    elif fault == "evidence":
        spec["physical_tests_required"][0]["status"] = "passed"
    elif fault == "rationale":
        next(r for r in spec["requirements"] if r["status"] == "unresolved")["unresolved_rationale"] = " "
    elif fault == "unit":
        req["check"]["unit"] = ""
    elif fault == "bound":
        req["check"]["nominal"] = True
    else:
        spec["metadata"]["regulated_certification_excluded"] = False
    assert not schema.is_valid(spec)
    assert not validate_spec_data(spec).ok


@pytest.mark.parametrize("key,bad", [("max", "unknown"), ("min", None), ("nominal", True)])
def test_non_numeric_bound_is_invalid_even_with_a_valid_bound(schema, spec, key, bad):
    check = spec["requirements"][0]["check"]
    check.update(min=1, nominal=2, max=3)
    check[key] = bad
    assert not schema.is_valid(spec)
    assert not validate_spec_data(spec).ok


@pytest.mark.parametrize("status,field,value", [
    ("unresolved", "check", None),
    ("unresolved", "check", {}),
    ("unresolved", "check", {"nominal": 1, "unit": "mm"}),
    ("verified_check", "unresolved_rationale", ""),
    ("verified_check", "unresolved_rationale", None),
])
def test_optional_fields_are_checked_when_present(schema, spec, status, field, value):
    req = next(r for r in spec["requirements"] if r["status"] == status)
    req[field] = value
    assert not schema.is_valid(spec)
    assert not validate_spec_data(spec).ok


def test_valid_optional_fields_do_not_change_status_counts(schema, spec):
    before = validate_spec_data(spec)
    open_req = next(r for r in spec["requirements"] if r["status"] == "unresolved")
    checked = next(r for r in spec["requirements"] if r["status"] == "verified_check")
    open_req["check"] = checked["check"]
    checked["unresolved_rationale"] = "Previous decision"
    schema.validate(spec)
    after = validate_spec_data(spec)
    assert after.ok and after.summary == before.summary
    assert after.unresolved == before.unresolved


@pytest.mark.parametrize("field", ["nominal", "min", "max", "tolerance"])
@pytest.mark.parametrize("value", [float("inf"), float("-inf"), float("nan")])
def test_nonfinite_check_fields_are_rejected_in_memory(spec, field, value):
    check = spec["requirements"][0]["check"]
    check.update(nominal=2)
    check[field] = value
    expected = "INVALID_TOLERANCE" if field == "tolerance" else "REQ_MISSING_CHECK"
    assert expected in {error.code for error in validate_spec_data(spec).errors}


def test_finite_large_integers_do_not_require_float_conversion(spec):
    spec["requirements"][0]["check"]["nominal"] = 10 ** 400
    assert validate_spec_data(spec).ok
