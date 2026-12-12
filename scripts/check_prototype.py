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


def verify_component(source, component, part, wall):
    box = component.BoundBox
    width, length, height = part["width"], part["length"], part["height"]
    expected = wall * length * (width + 2 * (height - wall))
    for measured, target in zip((box.XLength, box.YLength, box.ZLength), (width, length, height)):
        if not math.isclose(measured, target, abs_tol=0.0002):
            raise ValueError(f"{source} {part['name']} dimension {measured} differs from {target}")
    if not math.isclose(component.Volume, expected, rel_tol=1e-5):
        raise ValueError(f"{source} {part['name']} volume mismatch")
    print(source, part["name"], "volume", round(component.Volume, 4))


def check(directory):
    dimensions = json.loads((directory / "dimensions.json").read_text())
    print("FreeCAD", ".".join(FreeCAD.Version()[:3]))
    design = json.loads((directory / "design.json").read_text())
    parts = dimensions["parts"]
    wall = dimensions["wall"]
    if [p["name"] for p in parts] != ["tray", "insert"] or wall != 2:
        raise ValueError("Unexpected organizer section")
    for part in parts:
        name = part["name"]
        expected = float(design[name]["width"]) + (2 * wall if name == "tray" else 0)
        if not math.isclose(part["width"], expected):
            raise ValueError(f"{name} differs from the accepted design")
        shape = Part.read(str(directory / (name + ".step")))
        if not shape.isValid() or len(shape.Solids) != 1:
            raise ValueError(f"Expected one valid {name} solid")
        verify_component("STEP", shape, part, wall)
    with TemporaryDirectory() as temp:
        script = Path(temp) / "mesh.scad"
        script.write_text('import(' + json.dumps(str(directory / "organizer.3mf")) + ');')
        for source in [directory / "organizer.scad", script]:
            output = source.name + ".stl"
            subprocess.run(["openscad", "-o", output, str(source)], cwd=temp, check=True)
            mesh = Mesh.Mesh(str(Path(temp) / output))
            components = sorted(mesh.getSeparateComponents(), key=lambda c: c.BoundBox.XMin)
            if len(components) != 2 or not all(c.isSolid() for c in components):
                raise ValueError("Expected two closed components")
            print(source.name, "components", len(components))
            for component, part in zip(components, parts):
                verify_component(source.name, component, part, wall)


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
