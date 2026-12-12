"""Shared, offline organizer operations. Inputs and outputs are JSON-compatible."""

import json
import sys
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

from .units import exact_dimensions
from .organizer import _fmt, _mm, _unique, _validate, review


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def revision(design):
    _validate(design)
    return sha256(encoded(design)).hexdigest()


def check(design):
    return {**review(design), "revision": revision(design)}


def resize(design, width, source):
    _validate(design)
    # A Python caller can share a piece object. JSON always represents two values.
    candidate = {**design, "tray": dict(design["tray"]),
                 "insert": dict(design["insert"], width=width, source=source)}
    _validate(candidate)
    return candidate


def compare(design, widths):
    if not isinstance(widths, list) or not 2 <= len(widths) <= 32:
        raise ValueError("Provide 2 to 32 candidate widths")
    options = [check(resize(design, width, "Candidate")) for width in widths]
    return {"ok": any(o["ok"] for o in options), "base": revision(design), "options": options}


def label(text, field):
    if not isinstance(text, str) or not text.strip() or not text.isprintable() or len(text) > 120:
        raise ValueError(f"Expected 1–120 printable characters for {field}")


def has_interior(width):
    """The organizer insert has two illustrative 2 mm walls."""
    return width > 4


@exact_dimensions
def reconcile(design, observation):
    prediction = check(design)
    required = {"revision", "kind", "unit", "opening", "insert", "uncertainty", "source", "instrument"}
    if not isinstance(observation, dict) or set(observation) != required:
        raise ValueError("Incomplete or unsupported observation fields")
    if observation["revision"] != prediction["revision"]:
        raise ValueError("STALE_OBSERVATION: check the original design revision")
    if observation["kind"] not in ("synthetic", "measured") or observation["unit"] != "mm":
        raise ValueError("Expected synthetic or measured evidence in mm")
    for key in ("source", "instrument"):
        label(observation[key], key)
    opening, insert, u = (_mm(observation[k], k) for k in ("opening", "insert", "uncertainty"))
    if min(opening, insert) <= u:
        raise ValueError("Observed widths must exceed uncertainty")
    gap = opening - insert
    low, high = gap - 2 * u, gap + 2 * u
    verdict = "clear" if low >= 0 else "conflict" if high < 0 else "inconclusive"
    proposal = None
    blocked = None
    if verdict == "conflict" and prediction["ok"]:
        # Restore the original calculated margin under a constant-error hypothesis.
        width = Decimal(design["insert"]["width"]) + low - Decimal(prediction["gap_mm"])
        if not has_interior(width):
            blocked = "ASM-SECTION"
        elif width <= Decimal(design["insert"]["tolerance"]):
            blocked = "TOLERANCE"
        else:
            proposal = resize(design, _fmt(width), "Offset estimate from " + observation["kind"])
    return {
        "ok": prediction["ok"] and verdict == "clear",
        "prediction": prediction, "observation": observation, "observed_gap_mm": _fmt(gap),
        "interval_mm": [_fmt(low), _fmt(high)], "verdict": verdict, "proposal": proposal,
        "proposal_blocked": blocked,
        "hypothesis": "Constant total width error on the next revision" if proposal else None,
        "requires_new_observation": verdict != "clear" or observation["kind"] == "synthetic",
    }


OPERATIONS = {"fit.check": check, "design.compare": compare, "fit.reconcile": reconcile}


def calculate(operation, **inputs):
    if operation not in OPERATIONS:
        raise ValueError("Unknown operation")
    return OPERATIONS[operation](**deepcopy(inputs))


def read_inputs(path):
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    inputs = json.loads(text, object_pairs_hook=_unique)
    if not isinstance(inputs, dict):
        raise ValueError("Expected a JSON object")
    return inputs


def run(args):
    try:
        result = calculate(args.operation, **read_inputs(args.path))
        print(encoded(result).decode(), end="")
        return 0 if result["ok"] else 1
    except (ValueError, TypeError, OSError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
