import json
from copy import deepcopy

import pytest

from matter_commons.cli import main
from matter_commons.organizer import example
from matter_commons.studio import calculate, revision


@pytest.fixture
def job():
    design = example()
    design["insert"]["width"] = "79.4"
    return {
        "design": design,
        "observation": {
            "revision": revision(design), "kind": "synthetic", "unit": "mm",
            "opening": "79.5", "insert": "79.7", "uncertainty": "0.05",
            "source": "Illustrative pair", "instrument": "Simulated gauge",
        },
    }


def test_compare_and_recover(job, tmp_path, capsys):
    saved = deepcopy(job)
    result = calculate("design.compare", design=job["design"], widths=["79.8", "79.4"])
    assert [c["gap_mm"] for c in result["options"]] == ["-0.2", "0.2"]
    assert [c["ok"] for c in result["options"]] == [False, True]
    report = calculate("fit.reconcile", **job)
    assert report["prediction"]["gap_mm"] == "0.2"
    assert report["observed_gap_mm"] == "-0.2"
    assert report["interval_mm"] == ["-0.3", "-0.1"]
    assert report["verdict"] == "conflict"
    assert report["observation"]["kind"] == "synthetic"
    assert report["proposal"]["insert"]["width"] == "78.9"
    assert report["requires_new_observation"]
    assert job == saved
    path = tmp_path / "input.json"
    path.write_text(json.dumps(job))
    assert main(["studio", "fit.reconcile", str(path)]) == 1
    assert json.loads(capsys.readouterr().out) == report
    job["design"]["insert"]["width"] = "78.9"
    assert main(["studio", "fit.reconcile", str(path)]) == 1
    capsys.readouterr()
    path.write_text(json.dumps(job))
    assert main(["studio", "fit.reconcile", str(path)]) == 2
    assert "STALE" in json.loads(capsys.readouterr().out)["error"]


def test_ambiguous_reading_does_not_pass(job):
    job["observation"]["insert"] = "79.45"
    result = calculate("fit.reconcile", **job)
    assert result["verdict"] == "inconclusive" and not result["ok"]
    assert result["proposal"] is None


@pytest.mark.parametrize("key,bad", [
    ("unit", "in"), ("instrument", ""), ("kind", "certified"), ("source", " "),
    ("uncertainty", "-1"), ("insert", "0"), ("opening", "NaN"), ("revision", "old"),
])
def test_invalid_evidence(job, key, bad):
    job["observation"][key] = bad
    with pytest.raises(ValueError):
        calculate("fit.reconcile", **job)


def test_measured_does_not_override_a_failed_prediction(job):
    job["design"]["insert"]["width"] = "79.9"
    job["observation"].update(kind="measured", instrument="Gauge A", source="Test fixture",
                              revision=revision(job["design"]), insert="79")
    result = calculate("fit.reconcile", **job)
    assert not result["ok"] and result["verdict"] == "clear"
    assert result["proposal"] is None


def test_no_proposal_when_the_insert_would_have_no_interior(job):
    design = job["design"]
    design["tray"]["width"] = "5.6"
    design["insert"]["width"] = "5"
    job["observation"].update(revision=revision(design), opening="4", insert="5")
    report = calculate("fit.reconcile", **job)
    assert report["verdict"] == "conflict"
    assert report["proposal"] is None
    assert report["proposal_blocked"] == "ASM-SECTION"


def test_feedback_interval_is_independent_of_caller_precision(job):
    from decimal import localcontext

    job["observation"].update(opening="79.501", insert="79.702")
    expected = calculate("fit.reconcile", **job)
    with localcontext() as ctx:
        ctx.prec = 2
        assert calculate("fit.reconcile", **job) == expected
