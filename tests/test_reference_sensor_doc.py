import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "specs/env-sensor-v1/spec.json").read_text())
GUIDE = ROOT / "docs/reference-sensor.md"


def check_guide(text):
    expected = {r["id"]: r["status"] for r in SPEC["requirements"]}
    mentions = re.findall(r"\bREQ-ENV-[\w-]+", text)
    assert sorted(mentions) == sorted(expected)
    for key, status in expected.items():
        paragraph = next(p for p in text.split("\n\n") if key in p)
        assert ("unresolved" in paragraph.lower()) == (status == "unresolved"), key


def test_guide_matches_requirements():
    check_guide(GUIDE.read_text())


def test_invented_id_is_detected():
    with pytest.raises(AssertionError):
        check_guide(GUIDE.read_text() + "\n\nREQ-ENV-999")


def test_missing_id_is_detected():
    with pytest.raises(AssertionError):
        check_guide(GUIDE.read_text().replace("REQ-ENV-001", ""))
