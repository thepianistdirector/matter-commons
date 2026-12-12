import json
from pathlib import Path

import pytest

from matter_commons.cli import main
from matter_commons.packet import verify
from matter_commons.studio import calculate, write_new

ROOT = Path(__file__).resolve().parents[1]


def options(view):
    job = json.loads((ROOT / "examples/studio/offers.json").read_text())
    return {**job, "choose": "East", "view": view}


def test_reproducible_workshop_and_tamper(tmp_path):
    args = options("workshop")
    packet = calculate("packet.export", **args)
    assert packet == calculate("packet.export", **args)
    assert set(packet) >= {"design.json", "organizer.scad", "tray.step", "insert.step",
                           "organizer.3mf", "request.md", "materials.csv", "manifest.json"}
    assert b"South" not in b"".join(packet.values())
    dest = tmp_path / "case"
    write_new(packet, dest)
    assert verify(dest)["ok"]
    assert main(["verify-packet", str(dest)]) == 0
    (dest / "tray.step").write_bytes(b"changed")
    assert verify(dest)["changed"] == ["tray.step"]
    assert main(["verify-packet", str(dest)]) == 1


@pytest.mark.parametrize("profile", ["cost", "run"])
def test_selective_views(profile):
    args = options(profile)
    packet = calculate("packet.export", **args)
    assert set(packet) == {"README.md", "manifest.json", profile + ".json"}
    raw = b"".join(packet.values())
    assert b"Human example" not in raw and b"East" not in raw and b"North" not in raw
    assert (b"total_cents" in raw) == (profile == "cost")
    assert (b"PLA" in raw) == (profile == "run")


def test_no_selection_or_unavailable_cannot_export():
    for choose in [None, "West", "North"]:
        with pytest.raises(ValueError):
            calculate("packet.export", **{**options("workshop"), "choose": choose})


def test_reject_extra_and_linked_files(tmp_path):
    target = tmp_path / "draft"
    write_new(calculate("packet.export", **options("run")), target)
    (target / "notes").write_text("private")
    assert not verify(target)["ok"]
    (target / "link").symlink_to(target / "notes")
    with pytest.raises(ValueError):
        verify(target)


def test_manifest_revision_must_match_design(tmp_path):
    target = tmp_path / "mismatched"
    write_new(calculate("packet.export", **options("workshop")), target)
    path = target / "manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest["revision"] = "a" * 64
    path.write_text(json.dumps(manifest))
    assert not verify(target)["ok"]


@pytest.mark.parametrize("digest", [None, False, 0, "0" * 63, "x" * 64])
def test_missing_request_and_invalid_hash_are_drift(tmp_path, digest):
    target = tmp_path / "missing"
    files = calculate("packet.export", **options("workshop"))
    manifest = json.loads(files["manifest.json"])
    del files["request.md"]
    manifest["sha256"]["request.md"] = digest
    files["manifest.json"] = json.dumps(manifest).encode()
    write_new(files, target)
    assert verify(target) == {"ok": False, "changed": ["request.md"]}
    assert main(["verify-packet", str(target)]) == 1


@pytest.mark.parametrize("version", [True, 1.0])
def test_manifest_requires_integer_version(tmp_path, version):
    files = calculate("packet.export", **options("run"))
    manifest = json.loads(files["manifest.json"])
    files["manifest.json"] = json.dumps({**manifest, "version": version}).encode()
    write_new(files, tmp_path / "bad")
    with pytest.raises(ValueError):
        verify(tmp_path / "bad")


@pytest.mark.parametrize("view", ["cost", "run"])
@pytest.mark.parametrize("bad", [None, 1, "", "a" * 63, "A" * 64, "x" * 64])
def test_equal_invalid_revisions_do_not_bind_a_design(tmp_path, view, bad):
    from hashlib import sha256

    files = calculate("packet.export", **options(view))
    name = f"{view}.json"
    data = json.loads(files[name])
    manifest = json.loads(files["manifest.json"])
    data["revision"] = manifest["revision"] = bad
    files[name] = json.dumps(data).encode()
    manifest["sha256"][name] = sha256(files[name]).hexdigest()
    files["manifest.json"] = json.dumps(manifest).encode()
    target = tmp_path / "invalid"
    write_new(files, target)
    assert verify(target) == {"ok": False, "changed": ["manifest.json"]}
    assert main(["verify-packet", str(target)]) == 1
