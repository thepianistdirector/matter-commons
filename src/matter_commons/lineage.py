"""Validate sources and check one-dimensional, parallel spans in a shared frame."""

from dataclasses import dataclass, field
from decimal import Decimal, DecimalException

from .units import LENGTH, Quantity, Tolerance, UnitError, exact_dimensions


@dataclass(frozen=True)
class Issue:
    code: str
    path: str
    source: str
    message: str


@dataclass(frozen=True)
class Clearance:
    name: str
    source: str
    unit: str
    available: Decimal
    required: Decimal

    @property
    @exact_dimensions
    def margin(self) -> Decimal:
        return self.available - self.required


@dataclass
class Report:
    checks: list[Clearance] = field(default_factory=list)
    errors: list[Issue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _text(value):
    return isinstance(value, str) and bool(value.strip())


@exact_dimensions
def evaluate(graph: dict, requirements: set[str]) -> Report:
    """Check parameter bounds and sources before comparing any spans.

    Pass the IDs approved as sources. A bare ID carries no decision status.
    Use an explicit empty clearances object for a lineage-only graph.
    A direct gap uses the full difference between the opening and insert.
    A centered fit divides the difference between both sides and deducts
    the thickest wall from each. Coordinates are never transformed implicitly.
    """
    result = Report()
    if not isinstance(graph, dict):
        return Report(errors=[Issue("INVALID_GRAPH", "$", "", "Expected an object")])
    unknown = set(graph) - {"frames", "assumptions", "parameters", "clearances"}
    if unknown or "clearances" not in graph:
        return Report(errors=[Issue("INVALID_GRAPH", "$", "", "Check graph fields and clearances")])
    frames = graph.get("frames")
    assumptions = graph.get("assumptions", {})
    params = graph.get("parameters")
    rules = graph["clearances"]
    if not all(isinstance(v, dict) for v in (frames, assumptions, params, rules)) or not params:
        return Report(errors=[Issue("INVALID_GRAPH", "$", "", "Expected frames and parameters")])

    def known(source):
        if not _text(source):
            return False
        if source.startswith("ASM-"):
            return _text(assumptions.get(source))
        return source in requirements

    parameter_fields = {"artifact", "value", "unit", "frame", "source", "toleranceSource", "minus", "plus"}
    bounds = {}
    for name, p in params.items():
        path = f"parameters.{name}"
        if not _text(name) or not isinstance(p, dict) or not _text(p.get("artifact")):
            result.errors.append(Issue("INVALID_PARAMETER", path, "", "Name the artifact"))
            continue
        source = p.get("source")
        if set(p) - parameter_fields:
            result.errors.append(Issue("INVALID_PARAMETER", path, str(source), "Unsupported parameter field"))
            continue
        if not known(source):
            result.errors.append(Issue("ORPHAN", path, str(source), "Missing or unknown source"))
            continue
        if "toleranceSource" in p and not known(p["toleranceSource"]):
            result.errors.append(Issue("ORPHAN", path, source, "Unknown tolerance source"))
            continue
        frame = p.get("frame")
        if not _text(frame) or not _text(frames.get(frame)):
            result.errors.append(Issue("UNKNOWN_FRAME", path, source, "Declare the frame"))
            continue
        try:
            nominal = Quantity(p.get("value"), p.get("unit"))
            bounds[name] = Tolerance(p.get("minus"), p.get("plus")).bounds(nominal)
            if nominal.unit in LENGTH and bounds[name][0].value < 0:
                raise UnitError("Span extends below zero")
        except (UnitError, DecimalException) as exc:
            result.errors.append(Issue("INVALID_QUANTITY", path, source, str(exc)))
    if result.errors:
        return result

    for name, rule in rules.items():
        path = f"clearances.{name}"
        if not isinstance(rule, dict) or not known(rule.get("source")):
            result.errors.append(Issue("ORPHAN", path, "", "Unknown clearance source"))
            continue
        source = rule["source"]
        keys = ["opening", "insert", "minimum"]
        if "wall" in rule:
            keys.append("wall")
        if set(rule) - set(keys) - {"source"}:
            result.errors.append(Issue("INVALID_RULE", path, source, "Unsupported rule field"))
            continue
        refs = [rule.get(key) for key in keys]
        if any(not _text(ref) or ref not in bounds for ref in refs):
            result.errors.append(Issue("UNKNOWN_PARAMETER", path, source, f"Check {refs}"))
            continue
        if len({params[ref]["frame"] for ref in refs}) != 1:
            result.errors.append(Issue("FRAME_MISMATCH", path, source, "Use a common frame"))
            continue
        opening, insert, minimum, *walls = refs
        unit = params[opening]["unit"]
        bad = next((r for r in refs if params[r]["unit"] != unit or unit not in LENGTH), None)
        if bad:
            result.errors.append(Issue("UNIT_MISMATCH", f"{path}.{bad}", source,
                                       "Use the same explicit length unit for all spans"))
            continue
        try:
            gap = bounds[opening][0].value - bounds[insert][1].value
            if walls:
                gap = gap / 2 - bounds[walls[0]][1].value
            check = Clearance(name, source, unit, gap, bounds[minimum][1].value)
            margin = check.margin
        except (DecimalException, UnitError):
            result.errors.append(Issue("INVALID_QUANTITY", path, source,
                                       "Cannot represent the clearance exactly"))
            continue
        result.checks.append(check)
        if margin < 0:
            result.errors.append(Issue("CLEARANCE_CONFLICT", path, source,
                                       f"Available {gap} {unit}, required {check.required} {unit}"))
    return result
