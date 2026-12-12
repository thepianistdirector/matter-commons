"""Compare offline scenarios for sets of one tray and one insert."""

import csv
import io
import re
from copy import deepcopy
from decimal import Decimal

from .organizer import _mm, encoded, review
from .prototype import has_interior


def _name(value):
    if not isinstance(value, str) or not re.fullmatch("[A-Za-z0-9][A-Za-z0-9 ._-]{0,39}", value):
        raise ValueError("Expected a short shop or material label")


def _positive(values, minimum=1):
    if any(type(v) is not int or not minimum <= v <= 1_000_000 for v in values):
        raise ValueError(f"Expected whole numbers from {minimum} to 1000000")


def draft(design, material, quantities, offers, choose=None):
    from .studio import revision

    _name(material)
    if not isinstance(quantities, list) or not 1 <= len(quantities) <= 12:
        raise ValueError("Supply 1 to 12 quantities")
    _positive(quantities)
    if len(set(quantities)) != len(quantities):
        raise ValueError("Quantities must be distinct")
    if not isinstance(offers, list) or not 1 <= len(offers) <= 20:
        raise ValueError("Supply 1 to 20 scenarios")
    baseline = review(design)
    shops = set()
    options = []
    selected = None
    for offer in offers:
        required = {"shop", "material", "available"}
        if not isinstance(offer, dict) or type(offer.get("available")) is not bool:
            raise ValueError("Expected an offer with explicit availability")
        if offer["available"]:
            required.update(("width_tolerance_mm", "setup_cents", "set_cents"))
        if set(offer) != required:
            raise ValueError("Check offer fields")
        shop = offer["shop"]
        _name(shop)
        _name(offer["material"])
        if shop in shops:
            raise ValueError("Duplicate shop")
        shops.add(shop)
        option = {**offer, "requires_substitution": offer["material"] != material}
        options.append(option)
        if not offer["available"]:
            option["reason"] = "UNAVAILABLE"
            continue
        setup, price = offer["setup_cents"], offer["set_cents"]
        _positive((setup, price), minimum=0)
        tolerance = _mm(offer["width_tolerance_mm"], "width_tolerance_mm")
        if not has_interior(Decimal(design["insert"]["width"])):
            option["reason"] = "ASM-SECTION"
            continue
        if any(tolerance >= Decimal(design[k]["width"]) for k in ("tray", "insert")):
            option["reason"] = "INVALID_TOLERANCE"
            continue
        candidate = deepcopy(design)
        for key in ("tray", "insert"):
            piece = candidate[key]
            if tolerance > Decimal(piece["tolerance"]):
                piece.update(tolerance=str(tolerance), source="Offline shop assumption")
        fit = review(candidate)
        option.update(fit=fit, total_cents=[setup + price * qty for qty in quantities])
        if not (baseline["ok"] and fit["ok"]):
            option["reason"] = "FIT-01"
        elif choose == shop:
            selected = option
    if choose is not None and (not isinstance(choose, str) or choose not in shops):
        raise ValueError("Select a listed shop")
    # Keep inputs independent of the mutable options, including the human choice.
    inputs = deepcopy(dict(design=design, material=material, quantities=quantities,
                           offers=offers, choose=choose)) if selected else None
    return {
        "selection_inputs": inputs,
        "ok": selected is not None, "status": "draft", "transmission": "disabled",
        "revision": revision(design), "requested_material": material, "currency": "USD",
        "basis": "Offline estimates per two-piece set, excluding freight and tax",
        "quantities": quantities, "options": options, "selected": selected,
    }


def documents(result):
    """Only include the chosen scenario. Never send anything."""
    try:
        checked = draft(**result["selection_inputs"])
        if not checked["ok"] or encoded(checked) != encoded(result):
            raise ValueError("Expected an unchanged, passing choice")
    except (KeyError, TypeError, RecursionError) as exc:
        raise ValueError("An explicit, passing choice is required") from exc
    result = checked
    selected = result["selected"]
    output = io.StringIO()
    rows = csv.writer(output, lineterminator="\n")
    rows.writerow(["part", "material", "units_per_set", "drawing", "revision"])
    for name in ("tray", "insert"):
        rows.writerow([name, selected["material"], 1, name + ".step", result["revision"]])
    effective = selected["fit"]["design"]
    counts = ", ".join(map(str, result["quantities"]))
    text = f"""# Request for quotation · private draft

Design revision `{result['revision']}`. One set contains one tray and one insert.
Please quote {counts} sets separately in {selected['material']}. List setup, unit cost,
lead time, material assumptions, freight and taxes separately. Flag unavailable stock.

Dimensions in mm. See the two STEP solids and the source for nominal geometry.
Shop assumption ±{selected['width_tolerance_mm']} mm per piece.
Effective fit tolerances are tray ±{effective['tray']['tolerance']} mm and insert ±{effective['insert']['tolerance']} mm.
Confirm achievable tolerances and identify any changes before work begins.
Other tolerances, finish and delivery terms are open. Fit is analytical only.

No fabrication, purchase or transmission is authorized.
"""
    return {"materials.csv": output.getvalue().encode(), "request.md": text.encode()}
