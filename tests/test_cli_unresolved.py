import json
from pathlib import Path

from matter_commons.cli import main

SPEC = Path(__file__).resolve().parents[1] / "specs/env-sensor-v1/spec.json"


def test_open_questions_in_both_formats(capsys):
    args = ["validate-spec", str(SPEC), "--unresolved"]
    rows = [
        {k: req[k] for k in ("id", "category", "statement")}
        for req in json.loads(SPEC.read_text())["requirements"] if req["status"] == "unresolved"
    ]
    assert "REQ-ENV-010" in {r["id"] for r in rows}
    assert main(args) == 0
    text = capsys.readouterr().out
    assert text.splitlines() == [" · ".join(row.values()) for row in rows]
    assert main(args + ["--json"]) == 0
    assert json.loads(capsys.readouterr().out) == rows


def test_errors_take_priority(tmp_path, capsys):
    path = tmp_path / "bad.json"
    path.write_text("{}")
    args = ["validate-spec", str(path), "--unresolved"]
    assert main(args) == 1
    assert "MISSING_REQUIREMENTS" in capsys.readouterr().out
    assert main(args + ["--json"]) == 1
    assert not json.loads(capsys.readouterr().out)["ok"]


def test_no_decisions_and_multiline_input(tmp_path, capsys):
    obj = json.loads(SPEC.read_text())
    path = tmp_path / "copy.json"
    args = ["validate-spec", str(path), "--unresolved"]
    req = next(r for r in obj["requirements"] if r["status"] == "unresolved")
    req["statement"] = "One\nquestion"
    path.write_text(json.dumps(obj))
    assert main(args) == 0
    assert len(capsys.readouterr().out.splitlines()) == 1
    obj["requirements"].remove(req)
    for test in obj["physical_tests_required"]:
        test["verifies"] = [v for v in test["verifies"] if v != req["id"]]
    path.write_text(json.dumps(obj))
    assert main(args + ["--json"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_invalid_utf8_is_reported_as_a_read_error(tmp_path, capsys):
    path = tmp_path / "invalid.json"
    path.write_bytes(b"\xff")
    assert main(["validate-spec", str(path)]) == 1
    assert "SPEC_READ_ERROR" in capsys.readouterr().out
    assert main(["validate-spec", str(path), "--unresolved", "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["errors"][0]["code"] == "SPEC_READ_ERROR"


def test_nonfinite_numbers_cannot_hide_behind_open_questions(tmp_path, capsys):
    obj = json.loads(SPEC.read_text())
    path = tmp_path / "copy.json"
    original = obj["requirements"][0]["check"]
    for key, token, code in [
        ("nominal", "1e400", "REQ_MISSING_CHECK"),
        ("tolerance", "1e400", "INVALID_TOLERANCE"),
        ("min", "-1e400", "REQ_MISSING_CHECK"),
        ("max", "1e400", "REQ_MISSING_CHECK"),
        ("tolerance", "NaN", "SPEC_READ_ERROR"),
        ("nominal", "Infinity", "SPEC_READ_ERROR"),
        ("nominal", "-Infinity", "SPEC_READ_ERROR"),
    ]:
        obj["requirements"][0]["check"] = {**original, key: "sentinel"}
        path.write_text(json.dumps(obj).replace('"sentinel"', token))
        assert main(["validate-spec", str(path), "--unresolved", "--json"]) == 1
        errors = json.loads(capsys.readouterr().out)["errors"]
        assert code in {error["code"] for error in errors}
