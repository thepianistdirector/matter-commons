"""An agent proposes a width. The local checker owns the verdict."""

import json
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

from .organizer import _unique, review
from .prototype import has_interior
from .records import encoded, label, resize, revision


def brief(design, request):
    """Include only the needed dimensions and the user's explicit request."""
    label(request, "request")
    return {
        "version": 1, "request": request, "base": revision(design), "unit": "mm",
        "dimensions": {
            name: {k: design[name][k] for k in ("width", "tolerance")}
            for name in ("tray", "insert")
        },
        "rule": "FIT-01 requires tray minimum minus insert maximum >= 0. Width must exceed 4 mm.",
        "reply": {
            "base": "Copy the exact base digest",
            "insert_width_mm": "Positive decimal string, at most three decimal places",
            "reason": "One line, 1 to 120 printable characters",
        },
    }


def preview(design, proposal):
    if not isinstance(proposal, dict) or set(proposal) != {"base", "insert_width_mm", "reason"}:
        raise ValueError("Expected a single insert width, base and reason")
    proposal = dict(proposal)  # All three validated fields are strings.
    if proposal["base"] != revision(design):
        raise ValueError("STALE_PROPOSAL: regenerate against the current design")
    label(proposal["reason"], "reason")
    updated = resize(design, proposal["insert_width_mm"], "Reviewed width proposal")
    fit = review(updated)

    if not has_interior(Decimal(updated["insert"]["width"])):
        raise ValueError("ASM-SECTION: no insert interior")
    return {
        "ok": fit["ok"], "gap_mm": fit["gap_mm"], "errors": fit["errors"],
        "diff": {
            "insert." + k: [design["insert"][k], updated["insert"][k]]
            for k in ("width", "source") if design["insert"][k] != updated["insert"][k]
        },
        "proposal": proposal, "digest": sha256(encoded(proposal)).hexdigest(),
        "revision": revision(updated), "requires_new_observation": True,
    }


def assist(design, request, propose):
    """Inject an explicitly selected inference callback. No implicit provider or network."""
    context = brief(design, request)
    attempts = []
    for _ in range(2):
        candidate = propose(context)
        report = preview(design, candidate)
        attempts.append(report)
        if report["ok"]:
            break
        context = {
            **brief(design, request),
            "failed": {"width_mm": candidate["insert_width_mm"], "gap_mm": report["gap_mm"]},
        }
    return {"attempts": attempts, "ok": attempts[-1]["ok"], "applied": False}


def accept(args):
    """Explicit local decision, never registered as an agent operation."""
    from .studio import write_new

    try:
        original = Path(args.design).read_bytes()
        design = json.loads(original, object_pairs_hook=_unique)
        proposal = json.loads(Path(args.proposal).read_bytes(), object_pairs_hook=_unique)
        report = preview(design, proposal)
        if not report["ok"] or args.digest != report["digest"]:
            raise ValueError("Review a passing proposal and provide its exact digest")
        updated = resize(design, proposal["insert_width_mm"], "Reviewed width proposal")
        if original != Path(args.design).read_bytes():
            raise ValueError("STALE_PROPOSAL: input changed during review")
        write_new({"previous.json": original, "design.json": encoded(updated),
                   "decision.json": encoded(report)}, args.out)
        print(json.dumps({"ok": True, "revision": revision(updated)}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
