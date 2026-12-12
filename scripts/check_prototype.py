"""Independent reader check. Run with FreeCAD's Python modules and OpenSCAD."""

import json
import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import FreeCAD
import Mesh
import Part


def check(directory):
    dimensions = json.loads((directory / "dimensions.json").read_text())
    print("FreeCAD", ".".join(FreeCAD.Version()[:3]))
    total = 0
    for part in dimensions["parts"]:
        width, length, height = part["width"], part["length"], part["height"]
        wall = dimensions["wall"]
        expected = wall * length * (width + 2 * (height - wall))
        shape = Part.read(str(directory / (part["name"] + ".step")))
        assert shape.isValid() and len(shape.Solids) == 1
        assert math.isclose(shape.Volume, expected)
        assert math.isclose(shape.BoundBox.XLength, width)
        total += expected
        print(part["name"], "STEP volume", round(shape.Volume, 4))
    with TemporaryDirectory() as temp:
        script = Path(temp) / "mesh.scad"
        script.write_text('import(' + json.dumps(str(directory / "organizer.3mf")) + ');')
        for source in [directory / "organizer.scad", script]:
            output = source.name + ".stl"
            subprocess.run(["openscad", "-o", output, str(source)], cwd=temp, check=True)
            mesh = Mesh.Mesh(str(Path(temp) / output))
            assert mesh.isSolid() and mesh.countComponents() == 2
            assert math.isclose(mesh.Volume, total, rel_tol=1e-5)
            print(source.name, "combined volume", round(mesh.Volume, 4))


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
