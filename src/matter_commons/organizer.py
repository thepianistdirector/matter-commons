"""A portable two-piece example. Decimal strings are millimetres to 0.001 mm."""

import json
import re
from copy import deepcopy
from dataclasses import asdict
from decimal import Context, Decimal, localcontext
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from .lineage import evaluate
from .units import exact_dimensions


def example():
    def piece(width):
        return {"width": width, "tolerance": "0.2", "source": "Example assumption"}

    return {
        "version": 1, "unit": "mm", "frame": "tray-x",
        "tray": piece("80"), "insert": piece("79"),
    }


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field {key}")
        result[key] = value
    return result


def _mm(text, field):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,3})?", text):
        raise ValueError(f"{field} must be a decimal string in mm (0 to 999.999)")
    return Decimal(text)


def _fmt(value):
    return format(value.normalize(), "f")


def _validate(design):
    if not isinstance(design, dict) or design.keys() != example().keys():
        raise ValueError("Expected version, unit, frame, tray and insert")
    if type(design["version"]) is not int or design["version"] != 1:
        raise ValueError("Expected organizer version 1")
    if design["unit"] != "mm" or design["frame"] != "tray-x":
        raise ValueError("Use mm in the tray-x frame")
    for key in ("tray", "insert"):
        part = design[key]
        if not isinstance(part, dict) or set(part) != {"width", "tolerance", "source"}:
            raise ValueError(f"{key} needs width, tolerance and source")
        source = part["source"]
        if not isinstance(source, str) or not source.strip() or not source.isprintable() or len(source) > 40:
            raise ValueError(f"{key}.source needs 1–40 printable characters")
        width = _mm(part["width"], key + ".width")
        tol = _mm(part["tolerance"], key + ".tolerance")
        if width <= tol:
            raise ValueError(f"{key}.width must exceed its tolerance")


@exact_dimensions
def review(design):
    design = deepcopy(design)
    _validate(design)
    graph = {
        "frames": {"tray-x": "Across the opening, left to right"},
        "assumptions": {},
        "parameters": {},
        "clearances": {
            "total_gap": {"opening": "tray", "insert": "insert", "minimum": "limit", "source": "FIT-01"}
        },
    }
    for key in ("tray", "insert"):
        part = design[key]
        source = "ASM-" + key.upper()
        graph["assumptions"][source] = part["source"]
        tol = Decimal(part["tolerance"])
        graph["parameters"][key] = dict(
            artifact=key, frame="tray-x", unit="mm", source=source,
            value=Decimal(part["width"]), minus=tol, plus=tol,
        )
    graph["parameters"]["limit"] = dict(
        artifact="tray", frame="tray-x", unit="mm", source="FIT-01", value=0, minus=0, plus=0,
    )
    report = evaluate(graph, {"FIT-01"})
    result = {
        "ok": report.ok, "errors": [asdict(e) for e in report.errors],
        "rule": "FIT-01", "evidence": "Analytical width check only",
        "design": design,
    }
    if report.checks:
        gap = report.checks[0].margin
        width = Decimal(design["insert"]["width"])
        maximum = width + gap
        feasible = maximum > Decimal(design["insert"]["tolerance"])
        result.update(gap_mm=_fmt(gap), max_insert_mm=_fmt(maximum) if feasible else None)
    return result


def encoded(value):
    """Canonical bytes used for portable design revisions."""
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def revision(design):
    _validate(design)
    return sha256(encoded(design)).hexdigest()


def _current_review(result):
    checked = review(result["design"])
    if "revision" in result:
        checked["revision"] = revision(checked["design"])
    if result.get("ok") is not True or not checked["ok"] or checked != result:
        raise ValueError("Expected a current, passing review")
    return checked


def drawing(result):
    return _render(_current_review(result))


def _render(result):
    with localcontext(Context(prec=50)):
        return _drawing(result)


def _drawing(result):
    design = result["design"]
    tray, insert = design["tray"], design["insert"]
    span = Decimal(tray["width"]) - Decimal(tray["tolerance"])
    part = Decimal(insert["width"]) + Decimal(insert["tolerance"])
    length = 640 * part / span
    rows = []
    for piece, label, y in [(tray, "Tray opening", 298), (insert, "Insert", 374)]:
        rows.append(f"""<text x="40" y="{y}" font-size="18">{label}</text>
  <text x="220" y="{y}" font-size="18">{piece['width']} mm ± {piece['tolerance']} mm</text>
  <text x="40" y="{y + 24}" font-size="14">{escape(piece['source'])}</text>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 480" width="720" height="480"
 role="img" aria-labelledby="title desc" font-family="sans-serif" fill="#163836">
  <title id="title">Desk organizer · total gap {result['gap_mm']} mm</title>
  <desc id="desc">Widest insert inside the narrowest tray opening. Width only.</desc>
  <rect width="720" height="480" fill="#f6f5ed"/>
  <text x="40" y="42" font-size="14">MATTER COMMONS  /  DESK ORGANIZER  /  FIT-01</text>
  <text x="40" y="96" font-size="34">Fits · {result['gap_mm']} mm total gap</text>
  <path d="M40 136v78h640v-78" fill="none" stroke="#163836" stroke-width="5"/>
  <rect x="{40 + (640 - length) / 2}" y="146" width="{length}" height="52" fill="#8bcfbc"/>
  <text x="40" y="248" font-size="16">At the limits · {_fmt(span)} mm − {_fmt(part)} mm</text>
  {rows[0]}
  {rows[1]}
  <text x="40" y="450" font-size="14">tray-x · Analytical width check only · Minimum total gap 0 mm</text>
</svg>
"""


def publish_directory(stage, target):
    """Reserve a fresh destination. Keep the private staging permissions."""
    target.mkdir()
    try:
        stage.rename(target)
    except OSError:
        target.rmdir()
        raise


def export(result, destination):
    """Stage a complete set before publishing it to a new, empty directory."""
    result = _current_review(result)
    target = Path(destination)
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)
        for name, data in [("report", result), ("design", result["design"])]:
            text = json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False)
            (stage / f"{name}.json").write_bytes((text + "\n").encode())
        (stage / "fit.svg").write_bytes(_render(result).encode())
        publish_directory(stage, target)


def run(args):
    try:
        data = example()
        if args.design is not None:
            data = json.loads(Path(args.design).read_text(encoding="utf-8"), object_pairs_hook=_unique)
            _validate(data)
        if args.insert is not None:
            data["insert"].update(width=args.insert, source="Contributor edit")
        result = review(data)
    except (ValueError, OSError, RecursionError) as exc:
        result = {"ok": False, "errors": [{"code": "INVALID_DESIGN", "message": str(exc)}]}
    if result["ok"] and args.out is not None:
        try:
            export(result, args.out)
        except OSError as exc:
            result["ok"] = False
            result["errors"].append({"code": "EXPORT_ERROR", "message": str(exc)})
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        if "gap_mm" in result:
            print(f"FIT-01 · {result['evidence']} · worst total gap {result['gap_mm']} mm")
            for key in ("tray", "insert"):
                piece = data[key]
                print(f"{key}: {piece['width']} ± {piece['tolerance']} mm ({piece['source']})")
        for issue in result["errors"]:
            print(f"{issue['code']}: {issue['message']}")
        if result["ok"]:
            print("Fits" + (f" · exported to {args.out}" if args.out else ""))
        elif "max_insert_mm" in result and result["errors"][0]["code"] == "CLEARANCE_CONFLICT":
            if result["max_insert_mm"] is None:
                print("No positive insert span fits at these tolerances.")
                return 1
            print(f"Try an insert no wider than {result['max_insert_mm']} mm at this tolerance.")
    return 0 if result["ok"] else 1
