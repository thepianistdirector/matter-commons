"""Versioned, transport-independent JSON API for trusted local applications."""

from .studio import calculate

METHODS = {
    "fit.check": "Check total clearance. Inputs: design.",
    "design.compare": "Compare candidate widths. Inputs: design, widths (decimal strings in mm).",
    "fit.reconcile": "Compare readings and their uncertainty with a prediction. Inputs: design, observation.",
    "quote.draft": "Compare local sample offers only. Inputs: design, material, quantities, offers, optional choose.",
    "agent.brief": "Prepare a minimal brief without source notes. Inputs: design, request.",
    "agent.preview": "Preview a width proposal using its exact base. Inputs: design, proposal.",
}


def request(envelope):
    try:
        if not isinstance(envelope, dict) or set(envelope) != {"version", "operation", "inputs"}:
            raise ValueError("Expected version, operation and inputs")
        if type(envelope["version"]) is not int or envelope["version"] != 1:
            raise ValueError("Unsupported version")
        method = envelope["operation"]
        inputs = envelope["inputs"]
        if not isinstance(method, str) or method not in METHODS or not isinstance(inputs, dict):
            raise ValueError("Expected a supported calculation and an input object")
        return {"version": 1, "result": calculate(method, **inputs)}
    except (ValueError, TypeError, RecursionError) as exc:
        return {"version": 1, "error": str(exc)}
