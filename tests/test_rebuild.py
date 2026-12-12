import json
from hashlib import sha256
from pathlib import Path

import pytest

from matter_commons.cli import main
from matter_commons.packet import verify
from matter_commons.studio import calculate, write_new


@pytest.fixture
def workshop(tmp_path):
    fixture = Path(__file__).resolve().parents[1] / "examples/studio/workshop.json"
    job = json.loads(fixture.read_bytes())
    case = tmp_path / "source"
    write_new(calculate("packet.export", **job), case)
    return case


def test_recipient_rebuilds_without_offers_or_design_scripts(workshop, tmp_path, capsys):
    dest = tmp_path / "rebuilt"
    args = ["rebuild-packet", str(workshop), "--out", str(dest)]
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["matches"] == sorted(p.name for p in dest.iterdir())
    assert len(result["matches"]) == 6
    for out in dest.iterdir():
        assert out.read_bytes() == (workshop / out.name).read_bytes()
    assert main(args) == 2


@pytest.mark.parametrize("name", ["tray.step", "organizer.3mf", "organizer.scad", "dimensions.json"])
def test_even_consistently_rehashed_drift_stops_rebuild(workshop, tmp_path, capsys, name):
    dest = tmp_path / "blocked"
    file = workshop / name
    file.write_bytes(file.read_bytes() + b" modified")
    index = workshop / "manifest.json"
    data = json.loads(index.read_bytes())
    data["sha256"][name] = sha256(file.read_bytes()).hexdigest()
    index.write_text(json.dumps(data))
    assert verify(workshop)["ok"]
    assert main(["rebuild-packet", str(workshop), "--out", str(dest)]) == 1
    assert json.loads(capsys.readouterr().out)["changed"] == [name]
    assert not dest.exists()


def test_damaged_input_is_never_rebuilt(workshop, tmp_path):
    (workshop / "organizer.scad").write_text("broken")
    dest = tmp_path / "blocked"
    assert main(["rebuild-packet", str(workshop), "--out", str(dest)]) == 1
    assert not dest.exists()


def test_reject_nested_output_and_cost_only_view(workshop, tmp_path):
    nested = workshop / "nested"
    assert main(["rebuild-packet", str(workshop), "--out", str(nested)]) == 2
    assert not nested.exists()
    job = json.loads((Path(__file__).resolve().parents[1] / "examples/studio/workshop.json").read_bytes())
    job["view"] = "cost"
    source = tmp_path / "cost"
    write_new(calculate("packet.export", **job), source)
    assert main(["rebuild-packet", str(source), "--out", str(tmp_path / "bad")]) == 2
