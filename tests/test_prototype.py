import json
from collections import Counter
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

from matter_commons.cli import main
from matter_commons.organizer import example
from matter_commons.prototype import parts, prototype
from matter_commons.studio import calculate


def test_real_models_and_closed_print_mesh():
    design = example()
    files = prototype(design)
    assert files == prototype(design)
    assert b"insert_width = 79;" in files["organizer.scad"]
    assert json.loads(files["design.json"]) == design
    with ZipFile(BytesIO(files["organizer.3mf"])) as archive:
        assert archive.testzip() is None
        root = ET.fromstring(archive.read("3D/3dmodel.model"))
        assert root.get("unit") == "millimeter"
        assert len(root.findall(".//{*}item")) == 2
        objects = root.findall(".//{*}object")
        assert len(objects) == 2
        for obj, part in zip(objects, parts(design)):
            assert obj.get("name") == part.name
            vertices = obj.findall(".//{*}vertex")
            points = [(float(v.get("x")), float(v.get("y")), float(v.get("z"))) for v in vertices]
            assert max(p[0] for p in points) - min(p[0] for p in points) == pytest.approx(part.width)
            edges = Counter()
            volume = 0
            for tri in obj.findall(".//{*}triangle"):
                a, b, c = [int(tri.get("v" + str(i))) for i in range(1, 4)]
                edges.update([(a, b), (b, c), (c, a)])
                (x, y, z), (u, v, w), (l, m, n) = points[a], points[b], points[c]
                volume += (x*(v*n-w*m) - y*(u*n-w*l) + z*(u*m-v*l)) / 6
            assert all(count == edges[b, a] == 1 for (a, b), count in edges.items())
            assert volume == pytest.approx(part.volume)
            step = files[part.name + ".step"].decode()
            assert "MANIFOLD_SOLID_BREP(" in step and "SI_UNIT(.MILLI.,.METRE.)" in step
    assert json.loads(files["dimensions.json"])["frame"] == "tray-x"


def test_resolution_and_rejection(tmp_path):
    design = example()
    design["insert"]["width"] = "79.333"
    source = tmp_path / "case.json"
    source.write_text(json.dumps({"design": design}))
    target = tmp_path / "export"
    args = ["studio", "prototype.export", str(source), "--out", str(target)]
    assert main(args) == 0
    assert "79.333" in (target / "organizer.scad").read_text()
    assert main(args) == 2
    assert calculate("fit.check", design=design)["ok"]
    for width in ("79.8", "2"):
        design["insert"]["width"] = width
        with pytest.raises(ValueError):
            prototype(design)


def test_export_cleans_up_reservation_on_error(tmp_path, monkeypatch):
    from pathlib import Path
    from matter_commons.studio import write_new

    def fail(*args):
        raise OSError("rename failed")

    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(OSError):
        write_new({"part": b"data"}, tmp_path / "output")
    assert not list(tmp_path.iterdir())


def test_native_readers_reject_equal_volume_substitutions(tmp_path):
    import os
    import shutil
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    modules = Path("/usr/lib/freecad/lib")
    if not (modules / "FreeCAD.so").exists() or not shutil.which("openscad"):
        pytest.skip("Requires the documented Linux FreeCAD and OpenSCAD installation")
    data = json.loads((root / "examples/studio/accepted.json").read_bytes())
    for name, content in prototype(**data).items():
        (tmp_path / name).write_bytes(content)

    def check():
        return subprocess.run(
            ["/usr/bin/python3", root / "scripts/check_prototype.py", tmp_path],
            env={**os.environ, "PYTHONPATH": str(modules)}, capture_output=True, text=True,
        )

    baseline = check()
    assert baseline.returncode == 0, baseline.stderr
    source = tmp_path / "organizer.scad"
    original = source.read_text()
    source.write_text(original.replace("opening = 80;", "opening = 79.25;")
                      .replace("insert_width = 78.9;", "insert_width = 79.7;"))
    shifted = check()
    assert shifted.returncode != 0 and "tray dimension" in shifted.stderr

    # 78.125 * 16.384 == 80 * 16. The envelope and both volumes stay fixed.
    source.write_text(original.replace(
        "channel(opening + 2 * wall, tray_length, tray_height);",
        """difference() {
    cube([84, 160, 18]);
    translate([2.9375, -1, 1.616]) cube([78.125, 162, 18]);
}"""))
    hollow = check()
    assert hollow.returncode != 0 and "tray opening" in hollow.stderr


@pytest.fixture
def reader(monkeypatch):
    """Exercise the reader's guards even on CI hosts without the native tools."""
    import runpy
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    monkeypatch.setitem(sys.modules, "FreeCAD", SimpleNamespace(Version=lambda: ["test"]))
    monkeypatch.setitem(sys.modules, "Part", SimpleNamespace(makeLine=lambda *args: None))
    monkeypatch.setitem(sys.modules, "Mesh", SimpleNamespace())
    return runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/check_prototype.py"))


@pytest.mark.parametrize("name", ["design.json", "dimensions.json"])
@pytest.mark.parametrize("unit", [None, "in"])
def test_reader_requires_declared_millimetres(reader, tmp_path, name, unit):
    files = prototype(example())
    for key in ("design.json", "dimensions.json"):
        data = json.loads(files[key])
        if key == name:
            del data["unit"]
            if unit is not None:
                data["unit"] = unit
        (tmp_path / key).write_text(json.dumps(data))
    with pytest.raises(ValueError, match="mm"):
        reader["check"](tmp_path)


def test_section_counts_distinct_crossings_at_shared_edges(reader):
    from types import SimpleNamespace as Record

    def span(points):
        bounds = Record(Center=Record(y=80, z=9), XMin=0, XMax=84)
        vertices = [Record(Point=Record(x=x)) for x in points]
        shape = Record(BoundBox=bounds, section=lambda probe: Record(Vertexes=vertices))
        return reader["opening_span"](shape)

    assert span([84, 82, 82, 2, 2.0000001, 0]) == pytest.approx(80)
    for points in ([0, 2, 2, 84], [0, 2, 10, 82, 84]):
        with pytest.raises(ValueError, match="two walls"):
            span(points)
