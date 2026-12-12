"""Two open-ended, U-section channels. All geometry is in millimetres."""

from dataclasses import dataclass
from io import BytesIO
from math import dist
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

from .organizer import review

WALL = 2
SPACING = 8
SECTION_TRIANGLES = ((0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4), (0, 5, 6), (0, 6, 7))


@dataclass(frozen=True)
class Channel:
    name: str
    width: float
    length: int
    height: int

    @property
    def volume(self):
        return (self.width + 2 * (self.height - WALL)) * WALL * self.length

    def points(self):
        w, h, t = self.width, self.height, WALL
        profile = [(0, 0), (w, 0), (w, h), (w-t, h), (w-t, t), (t, t), (t, h), (0, h)]
        return [(x, y, z) for y in [0, self.length] for x, z in profile]


def has_interior(width):
    return width > 2 * WALL


def parts(design):
    if not review(design)["ok"]:
        raise ValueError("FIT-01: resolve the width conflict before export")
    width = float(design["insert"]["width"])
    if not has_interior(width):
        raise ValueError("ASM-SECTION: insert has no interior")
    return (Channel("tray", float(design["tray"]["width"]) + 2 * WALL, 160, 18),
            Channel("insert", width, 150, 12))


def sides():
    for i in range(8):
        j = (i + 1) % 8
        yield i, i + 8, j + 8, j


def triangles():
    for a, b, c in SECTION_TRIANGLES:
        yield a, b, c
        yield c + 8, b + 8, a + 8
    for a, b, c, d in sides():
        yield a, b, c
        yield a, c, d


def number(value):
    # Fixed point avoids loss of the last input digit in wide parts.
    return f"{value:.3f}".rstrip("0").rstrip(".")


def scad(design, tray, insert):
    return f"""// Desk organizer, mm. X spans the opening. Nominal dimensions only.
// FIT-01: check both tolerances in design.json again after any edit.
opening = {number(tray.width - 2 * WALL)};
insert_width = {number(insert.width)};
wall = {WALL};
tray_length = {tray.length};
insert_length = {insert.length};
tray_height = {tray.height};
insert_height = {insert.height};
spacing = {SPACING};

module channel(w, length, height) {{
    assert(w > 2 * wall && height > wall && wall > 0 && length > 0);
    difference() {{
        cube([w, length, height]);
        translate([wall, -1, wall]) cube([w - 2 * wall, length + 2, height]);
    }}
}}
channel(opening + 2 * wall, tray_length, tray_height);
translate([opening + 2 * wall + spacing, 0, 0])
    channel(insert_width, insert_length, insert_height);
""".encode()


def print_mesh(channels):
    root = ET.Element("model", xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
                      unit="millimeter")
    resources = ET.SubElement(root, "resources")
    build = ET.SubElement(root, "build")
    offset = 0
    for index, part in enumerate(channels, 1):
        obj = ET.SubElement(resources, "object", id=str(index), name=part.name, type="model")
        mesh = ET.SubElement(obj, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        for x, y, z in part.points():
            ET.SubElement(vertices, "vertex", x=number(x + offset), y=number(y), z=number(z))
        faces = ET.SubElement(mesh, "triangles")
        for a, b, c in triangles():
            ET.SubElement(faces, "triangle", v1=str(a), v2=str(b), v3=str(c))
        ET.SubElement(build, "item", objectid=str(index))
        offset += part.width + SPACING
    buffer = BytesIO()
    with ZipFile(buffer, "w") as package:
        package.writestr(ZipInfo("[Content_Types].xml"), """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>""")
        package.writestr(ZipInfo("_rels/.rels"), """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>""")
        package.writestr(ZipInfo("3D/3dmodel.model"), ET.tostring(root, encoding="utf-8", xml_declaration=True))
    return buffer.getvalue()


def step(part):
    """AP214 closed solid with planar faces, in the part's own coordinate system."""
    entities = []

    def add(line):
        ref = f"#{len(entities) + 1}"
        entities.append(f"{ref}={line};")
        return ref

    app = add("APPLICATION_CONTEXT('automotive design')")
    add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    context = add(f"PRODUCT_CONTEXT('',{app},'mechanical')")
    product = add(f"PRODUCT('{part.name}','{part.name}','',({context}))")
    version = add(f"PRODUCT_DEFINITION_FORMATION('1','',{product})")
    definition = add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
    item = add(f"PRODUCT_DEFINITION('design','',{version},{definition})")
    shape = add(f"PRODUCT_DEFINITION_SHAPE('','',{item})")
    mm = add("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    angle = add("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    solid = add("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    epsilon = add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-7),{mm},'distance_accuracy_value','')")
    space = add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({epsilon})) "
                f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{angle},{solid})) REPRESENTATION_CONTEXT('','3D'))")
    points = [add(f"CARTESIAN_POINT('',({x:.3f},{y:.3f},{z:.3f}))") for x, y, z in part.points()]
    coords = part.points()
    vertices = [add(f"VERTEX_POINT('',{point})") for point in points]
    edges = {}

    def direction(x, y, z):
        return add(f"DIRECTION('',({x:.1f},{y:.1f},{z:.1f}))")

    def axis(i, j):
        # All edges are parallel to an axis.
        return tuple((b > a) - (b < a) for a, b in zip(coords[i], coords[j]))

    def edge(i, j):
        forward = (j, i) not in edges
        if forward:
            vector = add(f"VECTOR('',{direction(*axis(i, j))},{dist(coords[i], coords[j]):.3f})")
            line = add(f"LINE('',{points[i]},{vector})")
            edges[i, j] = add(f"EDGE_CURVE('',{vertices[i]},{vertices[j]},{line},.T.)")
        ref = edges[i, j] if forward else edges[j, i]
        return add(f"ORIENTED_EDGE('',*,*,{ref},{'.T.' if forward else '.F.'})")

    faces = []
    for indices in [range(8), range(15, 7, -1), *sides()]:
        ids = list(indices)
        refs = [edge(i, j) for i, j in zip(ids, ids[1:] + ids[:1])]
        loop = add("EDGE_LOOP('',(" + ",".join(refs) + "))")
        bound = add(f"FACE_OUTER_BOUND('',{loop},.T.)")
        a, b, c = ids[:3]
        x, y, z = axis(a, b)
        u, v, w = axis(b, c)
        normal = direction(y*w-z*v, z*u-x*w, x*v-y*u)
        placement = add(f"AXIS2_PLACEMENT_3D('',{points[a]},{normal},{direction(x,y,z)})")
        plane = add(f"PLANE('',{placement})")
        faces.append(add(f"ADVANCED_FACE('',({bound}),{plane},.T.)"))
    shell = add("CLOSED_SHELL('',(" + ",".join(faces) + "))")
    body = add(f"MANIFOLD_SOLID_BREP('{part.name}',{shell})")
    representation = add(f"ADVANCED_BREP_SHAPE_REPRESENTATION('',({body}),{space})")
    add(f"SHAPE_DEFINITION_REPRESENTATION({shape},{representation})")
    return ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('Desk organizer'),'2;1');\n"
            f"FILE_NAME('{part.name}.step','2000-01-01T00:00:00',(''),(''),'Matter Commons','1','');\n"
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));\nENDSEC;\nDATA;\n"
            + "\n".join(entities) + "\nENDSEC;\nEND-ISO-10303-21;\n").encode()


def prototype(design):
    from .studio import encoded, revision

    channels = parts(design)
    dimensions = {
        "revision": revision(design), "frame": design["frame"], "unit": "mm",
        "assumption": "ASM-SECTION: illustrative open channels. No physical verification.",
        "wall": WALL, "spacing": SPACING, "parts": [vars(part) for part in channels],
        "tolerance": "Only the opening and insert width have specified tolerances in design.json.",
    }
    return {
        "design.json": encoded(design), "dimensions.json": encoded(dimensions),
        "organizer.scad": scad(design, *channels), "organizer.3mf": print_mesh(channels),
        **{part.name + ".step": step(part) for part in channels},
    }
