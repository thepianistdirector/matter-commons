import json
from copy import deepcopy
from pathlib import Path

import pytest

from matter_commons.assistant import assist, brief, preview
from matter_commons.cli import main
from matter_commons.organizer import example
from matter_commons.records import revision


def proposal(design, width):
    return {"base": revision(design), "insert_width_mm": width, "reason": "Try a wider insert"}


def test_agent_can_recover_without_writing():
    design = example()
    design["tray"]["source"] = "Private notes"
    original = deepcopy(design)
    calls = []

    def model(context):
        calls.append(context)
        return proposal(design, "79.8" if len(calls) == 1 else "79.4")

    session = assist(design, "Give me more room", model)
    assert len(calls) == 2 and len(session["attempts"]) == 2
    assert "Private notes" not in json.dumps(calls)
    assert calls[-1]["failed"]["gap_mm"] == "-0.2"
    assert session["attempts"][0]["ok"] is False
    assert session["attempts"][-1]["ok"] is True
    assert session["attempts"][-1]["diff"]["insert.width"] == ["79", "79.4"]
    assert design == original


def test_no_fallback_or_retry_on_provider_error():
    def offline(_):
        raise RuntimeError("Local model unavailable")

    with pytest.raises(RuntimeError, match="unavailable"):
        assist(example(), "Keep the wider option", offline)
    with pytest.raises(ValueError):
        preview(example(), {**proposal(example(), "79.4"), "order": True})


def test_human_accepts_exact_preview_then_can_restore(tmp_path):
    p = tmp_path / "design.json"
    proposal_path = tmp_path / "proposal.json"
    out = tmp_path / "accepted"
    design = example()
    design["tray"]["source"] = "Hand edited"
    p.write_text(json.dumps(design))
    suggestion = proposal(design, "79.4")
    proposal_path.write_text(json.dumps(suggestion))
    result = preview(design, suggestion)
    args = ["accept-design", str(p), str(proposal_path), "--out", str(out), "--digest"]
    assert main(args + ["wrong"]) == 2 and not out.exists()
    proposal_path.write_text(json.dumps(proposal(design, "79.5")))
    assert main(args + [result["digest"]]) == 2 and not out.exists()
    proposal_path.write_text(json.dumps(suggestion))
    assert main(args + [result["digest"]]) == 0
    after = json.loads((out / "design.json").read_text())
    assert after["tray"] == design["tray"] and after["insert"]["width"] == "79.4"
    assert (out / "previous.json").read_bytes() == p.read_bytes()
    assert main(args + [result["digest"]]) == 2


def test_stale_or_rejected_does_not_export(tmp_path):
    design = example()
    old = proposal(design, "79.4")
    design["tray"]["tolerance"] = "0.3"
    with pytest.raises(ValueError, match="STALE"):
        preview(design, old)
    bad = proposal(design, "81")
    assert not preview(design, bad)["ok"]
    assert brief(design, "Compare")["base"] == revision(design)


def test_conflict_cannot_be_accepted_even_with_digest(tmp_path):
    design = example()
    bad = proposal(design, "79.8")
    source, patch = tmp_path / "design.json", tmp_path / "change.json"
    source.write_text(json.dumps(design))
    patch.write_text(json.dumps(bad))
    dest = tmp_path / "declined"
    assert main(["accept-design", str(source), str(patch), "--out", str(dest),
                 "--digest", preview(design, bad)["digest"]]) == 2
    assert not dest.exists()


def test_reused_callback_dict_preserves_the_first_decision():
    design = example()
    shared = proposal(design, "79.8")

    def model(context):
        if "failed" in context:
            shared["insert_width_mm"] = "79.4"
        return shared

    first, second = assist(design, "Try a wider insert", model)["attempts"]
    shared["reason"] = "Changed later"
    assert first == preview(design, proposal(design, "79.8"))
    assert second == preview(design, proposal(design, "79.4"))


def test_documented_digest_matches_the_example():
    import re

    root = Path(__file__).resolve().parents[1]
    request = json.loads((root / "examples/studio/preview.json").read_bytes())
    digest = preview(**request)["digest"]
    instructions = (root / "docs/agent.md").read_text()
    assert re.findall(r"--digest ([0-9a-f]{64})", instructions) == [digest]


def test_preview_of_shared_inputs_matches_json_and_changes_only_the_insert():
    design = example()
    design["tray"] = design["insert"] = dict(width="79", tolerance="0", source="Common")
    candidate = proposal(design, "79.8")
    result = preview(design, candidate)
    assert result == preview(json.loads(json.dumps(design)), candidate)
    assert not result["ok"] and result["gap_mm"] == "-0.8"
    assert result["diff"]["insert.width"] == ["79", "79.8"]
    assert set(result["diff"]) == {"insert.width", "insert.source"}
    assert design["tray"]["width"] == design["insert"]["width"] == "79"
