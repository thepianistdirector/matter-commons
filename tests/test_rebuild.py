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


def update_manifest(folder, name):
    path = folder / "manifest.json"
    manifest = json.loads(path.read_bytes())
    digest = sha256((folder / name).read_bytes()).hexdigest()
    manifest["sha256"][name] = digest
    if name == "design.json":
        manifest["revision"] = digest
    path.write_text(json.dumps(manifest))


@pytest.mark.parametrize("name", ["fit.json", "materials.csv", "request.md", "README.md"])
def test_rehashed_supporting_file_cannot_silently_pass(workshop, tmp_path, capsys, name):
    path = workshop / name
    if name == "fit.json":
        path.write_text(json.dumps({**json.loads(path.read_bytes()), "gap_mm": "42"}))
    elif name == "materials.csv":
        path.write_bytes(path.read_bytes().replace(b"PLA", b"PETG"))
    else:
        path.write_bytes(path.read_bytes() + b" changed")
    update_manifest(workshop, name)
    assert verify(workshop)["ok"]
    dest = tmp_path / "blocked"
    assert main(["rebuild-packet", str(workshop), "--out", str(dest)]) == 1
    assert json.loads(capsys.readouterr().out)["changed"] == [name]
    assert not dest.exists()


def test_null_digest_and_absent_request_block_both_commands(workshop, tmp_path):
    path = workshop / "manifest.json"
    data = json.loads(path.read_bytes())
    data["sha256"]["request.md"] = None
    path.write_text(json.dumps(data))
    (workshop / "request.md").unlink()
    assert main(["verify-packet", str(workshop)]) == 1
    assert main(["rebuild-packet", str(workshop), "--out", str(tmp_path / "blocked")]) == 1


def test_rebuild_uses_one_snapshot(workshop, tmp_path, monkeypatch, capsys):
    path = workshop / "manifest.json"
    revision = json.loads(path.read_bytes())["revision"]
    read = Path.read_bytes
    seen = set()

    def changing_read(file):
        value = read(file)
        if file.parent == workshop:
            if file in seen:
                return b"{}"
            seen.add(file)
        return value

    monkeypatch.setattr(Path, "read_bytes", changing_read)
    assert main(["rebuild-packet", str(workshop), "--out", str(tmp_path / "new")]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["revision"] == revision
    assert len(report["checked"]) == 10 and len(report["matches"]) == 6


def test_rehashed_failed_design_is_drift(workshop, tmp_path):
    path = workshop / "design.json"
    design = json.loads(path.read_bytes())
    design["insert"]["width"] = "81"
    path.write_text(json.dumps(design))
    update_manifest(workshop, path.name)
    assert verify(workshop)["ok"]
    dest = tmp_path / "blocked"
    assert main(["rebuild-packet", str(workshop), "--out", str(dest)]) == 1
    assert not dest.exists()


def test_unknown_generator_is_explicit(workshop, tmp_path, capsys):
    path = workshop / "manifest.json"
    manifest = json.loads(path.read_bytes())
    path.write_text(json.dumps({**manifest, "generator": "unknown"}))
    assert main(["rebuild-packet", str(workshop), "--out", str(tmp_path / "blocked")]) == 1
    assert json.loads(capsys.readouterr().out)["stage"] == "generator"
