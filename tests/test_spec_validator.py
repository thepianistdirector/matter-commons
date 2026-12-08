from __future__ import annotations

import copy
import json
import pathlib
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
REF_SPEC_PATH = REPO_ROOT / "specs" / "env-sensor-v1" / "spec.json"


def _load_ref_spec() -> dict:
    return json.loads(REF_SPEC_PATH.read_text(encoding="utf-8"))


def test_reference_spec_is_valid_and_complete() -> None:
    from matter_commons.spec_validator import validate_spec_file

    result = validate_spec_file(REF_SPEC_PATH)
    assert result.ok, f"Reference spec failed validation: {result.errors}"
    assert result.summary["total_requirements"] >= 8
    assert result.summary["unresolved_requirements"] >= 1
    assert result.summary["physical_tests_required"] >= 3
    assert (REPO_ROOT / "specs" / "env-sensor-v1" / "SPEC.md").is_file()


def test_rejects_requirement_missing_measurable_check_and_unresolved_rationale() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec = _load_ref_spec()
    spec["requirements"].append(
        {
            "id": "REQ-ENV-999",
            "category": "mechanical",
            "statement": "Enclosure should feel sturdy.",
            "status": "verified_check",
        }
    )
    result = validate_spec_data(spec)
    assert not result.ok
    codes = {err.code for err in result.errors}
    assert "REQ_MISSING_CHECK" in codes


def test_rejects_unresolved_requirement_without_rationale() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec = _load_ref_spec()
    spec["requirements"].append(
        {
            "id": "REQ-ENV-998",
            "category": "environmental",
            "statement": "Chemical splash compatibility TBD.",
            "status": "unresolved",
            "unresolved_rationale": "",
        }
    )
    result = validate_spec_data(spec)
    assert not result.ok
    codes = {err.code for err in result.errors}
    assert "UNRESOLVED_MISSING_RATIONALE" in codes


def test_rejects_regulated_or_safety_critical_scope() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec_flag = _load_ref_spec()
    spec_flag["metadata"]["regulated_certification_excluded"] = False
    res1 = validate_spec_data(spec_flag)
    assert not res1.ok
    assert "REGULATED_USE_FORBIDDEN" in {e.code for e in res1.errors}

    spec_claim = _load_ref_spec()
    spec_claim["requirements"].append(
        {
            "id": "REQ-ENV-997",
            "category": "safety",
            "statement": "Device achieves IEC 61508 SIL 2 certified safety shutdown.",
            "status": "verified_check",
            "check": {
                "metric": "sil_level",
                "unit": "level",
                "nominal": 2,
                "verification_method": "physical_test",
            },
        }
    )
    res2 = validate_spec_data(spec_claim)
    assert not res2.ok
    assert "REGULATED_USE_FORBIDDEN" in {e.code for e in res2.errors}

    for claim in ("Enclosure must be UL-listed.", "Housing is UL listed.", "Unit is CE-certified.", "ATEX-certified housing."):
        spec_hyphen = _load_ref_spec()
        spec_hyphen["requirements"][0]["statement"] = claim
        res = validate_spec_data(spec_hyphen)
        assert "REGULATED_USE_FORBIDDEN" in {e.code for e in res.errors}, claim


def test_rejects_missing_or_unbacked_physical_tests() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec_empty = _load_ref_spec()
    spec_empty["physical_tests_required"] = []
    res1 = validate_spec_data(spec_empty)
    assert not res1.ok
    assert "PHYSICAL_TESTS_REQUIRED" in {e.code for e in res1.errors}

    spec_fake_pass = copy.deepcopy(_load_ref_spec())
    spec_fake_pass["physical_tests_required"][0]["status"] = "passed"
    spec_fake_pass["physical_tests_required"][0].pop("built_revision", None)
    spec_fake_pass["physical_tests_required"][0].pop("test_equipment", None)
    res2 = validate_spec_data(spec_fake_pass)
    assert not res2.ok
    assert "PHYSICAL_TEST_EVIDENCE_MISSING" in {e.code for e in res2.errors}


def test_rejects_duplicate_requirement_ids() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec = _load_ref_spec()
    dup = copy.deepcopy(spec["requirements"][0])
    spec["requirements"].append(dup)
    result = validate_spec_data(spec)
    assert not result.ok
    assert "DUPLICATE_REQ_ID" in {e.code for e in result.errors}


def test_cli_validate_spec_exit_codes_and_json_output(tmp_path: pathlib.Path) -> None:
    cli = shutil.which("matter-commons") or str(pathlib.Path(sys.executable).parent / "matter-commons")
    assert pathlib.Path(cli).is_file(), "matter-commons console script is not installed"
    ok_proc = subprocess.run(
        [cli, "validate-spec", str(REF_SPEC_PATH), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok_proc.returncode == 0, ok_proc.stderr
    payload = json.loads(ok_proc.stdout)
    assert payload["ok"] is True

    bad_spec = _load_ref_spec()
    bad_spec["metadata"]["regulated_certification_excluded"] = False
    bad_path = tmp_path / "bad_spec.json"
    bad_path.write_text(json.dumps(bad_spec), encoding="utf-8")

    bad_proc = subprocess.run(
        [cli, "validate-spec", str(bad_path), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad_proc.returncode == 1
    bad_payload = json.loads(bad_proc.stdout)
    assert bad_payload["ok"] is False
    assert any(err["code"] == "REGULATED_USE_FORBIDDEN" for err in bad_payload["errors"])


def test_rejects_malformed_physical_test_verifies() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec_obj = _load_ref_spec()
    spec_obj["physical_tests_required"][0]["verifies"] = [{"id": "REQ-ENV-001"}]
    res1 = validate_spec_data(spec_obj)
    assert not res1.ok
    assert "UNKNOWN_VERIFIED_REQ" in {e.code for e in res1.errors}

    spec_str = _load_ref_spec()
    spec_str["physical_tests_required"][0]["verifies"] = "REQ-ENV-001"
    res2 = validate_spec_data(spec_str)
    assert not res2.ok
    assert "INVALID_VERIFIES" in {e.code for e in res2.errors}


def test_malformed_enum_fields_return_diagnostics() -> None:
    from matter_commons.spec_validator import validate_spec_data

    spec = _load_ref_spec()
    spec["requirements"][0]["status"] = []
    spec["requirements"][1]["check"]["verification_method"] = ["physical_test"]
    spec["physical_tests_required"][0]["status"] = {"x": 1}
    result = validate_spec_data(spec)
    codes = {e.code for e in result.errors}
    assert {"INVALID_REQ_STATUS", "REQ_MISSING_CHECK", "INVALID_PHYSICAL_TEST_STATUS"} <= codes


def test_reference_spec_checks_every_axis_and_both_temperature_limits() -> None:
    spec = _load_ref_spec()
    checks = {r["check"]["metric"]: r["check"] for r in spec["requirements"] if r["status"] == "verified_check"}
    for metric in (
        "enclosure_outer_length",
        "enclosure_outer_width",
        "enclosure_outer_height",
        "mounting_hole_pitch_x",
        "mounting_hole_pitch_y",
    ):
        assert metric in checks, metric
    assert checks["component_min_operating_temperature_rating"]["max"] <= -20.0
    assert checks["component_max_operating_temperature_rating"]["min"] >= 70.0
