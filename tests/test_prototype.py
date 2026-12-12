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
