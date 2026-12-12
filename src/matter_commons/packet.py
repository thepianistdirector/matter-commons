"""Explicit export views. Verification reads bytes, never model code."""

import json
from hashlib import sha256
from pathlib import Path

from .organizer import _unique
from .prototype import prototype
from .quotes import documents, draft
from .records import encoded

VIEWS = {
    "workshop": {"organizer.scad", "organizer.3mf", "tray.step", "insert.step", "design.json",
                 "dimensions.json", "request.md", "materials.csv", "fit.json"},
    "cost": {"cost.json"},
    "run": {"run.json"},
}


def hashes(files):
    return {name: sha256(content).hexdigest() for name, content in files.items()}


def packet(view, design, material, quantities, offers, choose=None):
    if view not in VIEWS:
        raise ValueError("Choose workshop, cost or run")
    quote = draft(design, material, quantities, offers, choose)
    selected = quote["selected"]
    if not selected:
        raise ValueError("Select a passing offer first")
    common = {"version": 1, "revision": quote["revision"], "status": "draft", "view": view}
    if view == "workshop":
        files = prototype(design) | documents(quote)
        files["fit.json"] = encoded(selected["fit"])
        purpose = "Review nominal geometry and the analytical width check. Read request.md for open terms."
    elif view == "cost":
        files = {"cost.json": encoded({
            **common, "quantities": quantities, "currency": quote["currency"],
            "total_cents": selected["total_cents"], "basis": quote["basis"],
        })}
        purpose = "Compare cost estimates. No shop, material, geometry or competing offers included."
    else:
        files = {"run.json": encoded({
            **common, "quantity_options": quantities, "material": selected["material"],
            "parts_per_set": {"insert": 1, "tray": 1}, "approval": "none",
        })}
        purpose = "Discuss a possible run. Quantities are alternatives. Costs and design files are omitted."
    files["README.md"] = (
        f"# Desk organizer · {view} draft\n\n{purpose}\n\n"
        "No order or transmission is authorized. No physical results are asserted.\n"
        "Compare these files with manifest.json using matter-commons verify-packet. "
        "A matching digest alone does not authenticate a sender.\n"
    ).encode()
    files["manifest.json"] = encoded({**common, "sha256": hashes(files)})
    return files


def verify(path):
    root = Path(path)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Expected a packet directory")
    items = list(root.iterdir())
    if any(p.is_symlink() or not p.is_file() for p in items):
        raise ValueError("Only regular files are allowed")
    manifest = json.loads((root / "manifest.json").read_bytes(), object_pairs_hook=_unique)
    if not isinstance(manifest, dict) or manifest.get("version") != 1 or manifest.get("status") != "draft":
        raise ValueError("Unsupported manifest")
    expected = manifest["sha256"]
    names = VIEWS[manifest["view"]] | {"README.md"}
    if not isinstance(expected, dict) or set(expected) != names:
        raise ValueError("Unexpected inventory")
    actual = {p.name: sha256(p.read_bytes()).hexdigest() for p in items if p.name != "manifest.json"}
    changed = sorted(name for name in names | actual.keys() if expected.get(name) != actual.get(name))
    if not changed:
        view = manifest["view"]
        if view == "workshop":
            actual_revision = actual["design.json"]
        else:
            payload = json.loads((root / f"{view}.json").read_bytes(), object_pairs_hook=_unique)
            actual_revision = payload["revision"]
        if actual_revision != manifest["revision"]:
            changed.append("manifest.json")
    return {"ok": not changed, "changed": changed}


def run(args):
    try:
        result = verify(args.path)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2


def rebuild(source, destination):
    """Regenerate geometry using local code, never evaluating the received scripts."""
    from .studio import write_new

    root = Path(source)
    target = Path(destination)
    if target.resolve().is_relative_to(root.resolve()):
        raise ValueError("Choose an independent output directory")
    integrity = verify(root)
    if not integrity["ok"]:
        return {**integrity, "stage": "inventory"}
    manifest = json.loads((root / "manifest.json").read_bytes(), object_pairs_hook=_unique)
    if manifest["view"] != "workshop":
        raise ValueError("Only workshop packets contain design inputs")
    data = json.loads((root / "design.json").read_bytes(), object_pairs_hook=_unique)
    generated = prototype(data)
    changed = sorted(name for name, digest in hashes(generated).items()
                     if manifest["sha256"].get(name) != digest)
    if changed:
        return {"ok": False, "stage": "regeneration", "changed": changed}
    write_new(generated, target)
    return {
        "ok": True, "revision": manifest["revision"], "matches": sorted(generated),
        "evidence": "Digital geometry replay only",
        "not_rebuilt": sorted(set(manifest["sha256"]) - set(generated)),
    }


def run_rebuild(args):
    try:
        result = rebuild(args.path, args.out)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
