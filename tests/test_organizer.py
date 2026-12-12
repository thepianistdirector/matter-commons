import json
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest


def run(*args, expected=0):
    proc = subprocess.run(
        [sys.executable, "-m", "matter_commons.cli", "organizer", *map(str, args), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == expected, proc.stderr
    return json.loads(proc.stdout)


def test_edit_review_transfer_and_reopen(tmp_path):
    assert run()["gap_mm"] == "0.6"
    broken = tmp_path / "broken"
    failed = run("--insert", "79.8", "--out", broken, expected=1)
    assert failed["gap_mm"] == "-0.2" and not failed["ok"]
    assert failed["errors"][0]["code"] == "CLEARANCE_CONFLICT"
    assert failed["errors"][0]["source"] == "FIT-01"
    assert failed["max_insert_mm"] == "79.6"
    assert not broken.exists()
    assert run("--insert", "79.6")["gap_mm"] == "0"
    corrected = tmp_path / "corrected"
    assert run("--insert", "79.4", "--out", corrected)["gap_mm"] == "0.2"
    design = corrected / "design.json"
    record = json.loads(design.read_text())
    assert record["insert"]["source"] == "Contributor edit"
    assert record["insert"]["width"] == "79.4"
    assert record["unit"] == "mm"
    assert record["frame"] == "tray-x"
    assert record["insert"]["tolerance"] == "0.2"
    assert record["tray"]["source"] == "Example assumption"
    drawing = ET.parse(corrected / "fit.svg").getroot()
    assert "FIT-01" in "".join(drawing.itertext())
    assert "79.4 mm" in "".join(drawing.itertext())
    assert not drawing.findall(".//*[@href]")
    other = tmp_path / "moved"
    assert run("--design", design, "--out", other)["ok"]
    for name in ["fit.svg", "design.json", "report.json"]:
        assert (corrected / name).read_bytes() == (other / name).read_bytes()
    assert run("--out", corrected, expected=1)["errors"][0]["code"] == "EXPORT_ERROR"
    assert json.loads(design.read_text()) == record


@pytest.mark.parametrize("bad", ["0", "-1", "NaN", "Infinity", "79.6001", "1e300", "3in", "0.1"])
def test_invalid_numbers(bad):
    assert run("--insert", bad, expected=1)["errors"][0]["code"] == "INVALID_DESIGN"


def test_editing_the_source_changes_the_result(tmp_path):
    dest = tmp_path / "case"
    run("--out", dest)
    design = dest / "design.json"
    source = json.loads(design.read_text())
    source["tray"]["width"] = "79"
    design.write_text(json.dumps(source))
    assert run("--design", design, expected=1)["gap_mm"] == "-0.4"
    source["tray"]["width"] = "80"
    source["tray"]["source"] = "A < B & C"
    design.write_text(json.dumps(source))
    run("--design", design, "--out", tmp_path / "escaped")
    assert "A < B & C" in "".join(ET.parse(tmp_path / "escaped/fit.svg").getroot().itertext())
    for key, value in [("unit", "in"), ("frame", "other"), ("version", 2), ("width", 10)]:
        design.write_text(json.dumps({**source, key: value}))
        assert run("--design", design, expected=1)["errors"][0]["code"] == "INVALID_DESIGN"
    for raw in ["{", "null", '{"a":1,"a":2}']:
        design.write_text(raw)
        assert not run("--design", design, expected=1)["ok"]


def test_no_silent_default_or_impossible_recommendation(tmp_path):
    assert run("--design", "", expected=1)["errors"][0]["code"] == "INVALID_DESIGN"
    run("--out", tmp_path / "input")
    design = tmp_path / "input/design.json"
    data = json.loads(design.read_text())
    data["tray"]["width"] = "0.3"
    design.write_text(json.dumps(data))
    assert run("--design", design, expected=1)["max_insert_mm"] is None


def test_python_export_requires_an_unchanged_passing_result(tmp_path):
    from matter_commons.organizer import example, export, review

    design = example()
    report = review(design)
    design["insert"]["width"] = "79.8"
    assert report["design"]["insert"]["width"] == "79"
    report["design"]["insert"]["width"] = "79.4"
    for invalid in (report, review(design)):
        with pytest.raises(ValueError):
            export(invalid, tmp_path / "blocked")
        assert not (tmp_path / "blocked").exists()


def test_gap_and_maximum_are_independent_of_decimal_context():
    from decimal import localcontext
    from matter_commons.organizer import example, review

    design = example()
    design["insert"]["width"] = "79.601"
    for precision in (2, 4, 28, 60):
        with localcontext() as ctx:
            ctx.prec = precision
            report = review(design)
            assert not report["ok"]
            assert (report["gap_mm"], report["max_insert_mm"]) == ("-0.001", "79.6")


def test_failed_publication_removes_only_owned_empty_directory(tmp_path, monkeypatch):
    from pathlib import Path
    from matter_commons.organizer import example, export, review

    def fail(*args):
        raise OSError("rename failed")

    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(OSError):
        export(review(example()), tmp_path / "export")
    assert not list(tmp_path.iterdir())


def test_drawing_rejects_stale_geometry_and_stale_verdict():
    from matter_commons.organizer import drawing, example, review

    result = review(example())
    assert "Fits" in drawing(result)
    result["design"]["insert"]["width"] = "79.8"
    with pytest.raises(ValueError):
        drawing(result)
    altered = {**review(example()), "gap_mm": "8"}
    with pytest.raises(ValueError):
        drawing(altered)


def test_revision_bound_review_survives_export_but_not_an_edit(tmp_path):
    from hashlib import sha256
    from matter_commons.organizer import drawing, example, export, review

    design = example()
    design["insert"]["source"] = "Trial ± 0.2"
    payload = (json.dumps(design, sort_keys=True, indent=2) + "\n").encode()
    report = dict(review(design), revision=sha256(payload).hexdigest())
    assert drawing(report) == drawing(review(design))
    export(report, tmp_path / "good")
    assert json.loads((tmp_path / "good/report.json").read_bytes()) == report

    changed = json.loads(json.dumps(report))
    changed["design"]["tray"]["source"] = "Revised assumption"
    for invalid in (changed, dict(report, revision=None), dict(report, extra=True),
                    dict(report, gap_mm="5"), dict(report, ok=1)):
        with pytest.raises(ValueError):
            drawing(invalid)
        with pytest.raises(ValueError):
            export(invalid, tmp_path / "bad")
    assert not (tmp_path / "bad").exists()
