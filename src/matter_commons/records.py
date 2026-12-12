"""Portable organizer record primitives."""

import json
from copy import deepcopy
from hashlib import sha256

from .organizer import _validate


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def revision(design):
    _validate(design)
    return sha256(encoded(design)).hexdigest()


def resize(design, width, source):
    _validate(design)
    candidate = deepcopy(design)
    candidate["insert"].update(width=width, source=source)
    _validate(candidate)
    return candidate


def label(text, field):
    if not isinstance(text, str) or not text.strip() or not text.isprintable() or len(text) > 120:
        raise ValueError(f"Expected 1–120 printable characters for {field}")
