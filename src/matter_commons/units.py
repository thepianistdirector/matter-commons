"""Quantities in explicit units. Tolerance magnitudes use the nominal scale."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Context, Decimal, Inexact, localcontext
from functools import total_ordering, wraps

LENGTH = {"mm": Decimal(1), "um": Decimal("0.001"), "in": Decimal("25.4")}
ABSOLUTE = {"C": "delta_C", "K": "delta_K"}
DELTAS = set(ABSOLUTE.values())
UNITS = set(LENGTH) | set(ABSOLUTE) | DELTAS | {"deg", "V", "kV", "mA", "W"}


class UnitError(ValueError):
    """An unsupported value, conversion or arithmetic operation."""


def exact_dimensions(operation):
    """Use a private context and refuse loss of precision in dimensional checks."""
    @wraps(operation)
    def calculate(*args, **kwargs):
        with localcontext(Context(prec=50)) as context:
            context.traps[Inexact] = True
            try:
                return operation(*args, **kwargs)
            except Inexact as exc:
                raise UnitError("Dimension exceeds supported precision") from exc

    return calculate


def number(value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (float, int, Decimal)):
        raise UnitError("Expected a number")
    result = Decimal(str(value))
    if not result.is_finite():
        raise UnitError("Expected a finite value")
    return result


@total_ordering
@dataclass(frozen=True, eq=False)
class Quantity:
    value: Decimal
    unit: str

    def __post_init__(self):
        if not isinstance(self.unit, str) or self.unit not in UNITS:
            raise UnitError(f"Unknown unit {self.unit!r}")
        value = number(self.value)
        if (self.unit == "K" and value < 0) or (self.unit == "C" and value < Decimal("-273.15")):
            raise UnitError("Temperature below absolute zero")
        object.__setattr__(self, "value", value)

    def to(self, unit: str) -> Quantity:
        # Conversions such as millimetres to inches can require rounding.
        with localcontext(Context(prec=50)):
            return self._convert(unit)

    def _convert(self, unit: str) -> Quantity:
        if unit == self.unit:
            return self
        if self.unit in LENGTH and unit in LENGTH:
            return Quantity(self.value * LENGTH[self.unit] / LENGTH[unit], unit)
        if self.unit in ABSOLUTE and unit in ABSOLUTE:
            offset = Decimal("273.15") if unit == "K" else Decimal("-273.15")
            return Quantity(self.value + offset, unit)
        if self.unit in DELTAS and unit in DELTAS:
            return Quantity(self.value, unit)
        if {self.unit, unit} == {"V", "kV"}:
            return Quantity(self.value * (1000 if unit == "V" else Decimal("0.001")), unit)
        raise UnitError(f"Cannot convert {self.unit} to {unit}")

    def _same(self, other: Quantity) -> None:
        if self.unit != other.unit:
            raise UnitError(f"Explicit conversion required for {self.unit} and {other.unit}")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Quantity):
            return NotImplemented
        self._same(other)
        return self.value == other.value

    def __lt__(self, other: Quantity) -> bool:
        self._same(other)
        return self.value < other.value

    @exact_dimensions
    def __add__(self, other: Quantity) -> Quantity:
        if self.unit in ABSOLUTE:
            if other.unit != ABSOLUTE[self.unit]:
                raise UnitError(f"Expected a difference in {ABSOLUTE[self.unit]}")
        elif other.unit in ABSOLUTE:
            return other + self
        else:
            self._same(other)
        return Quantity(self.value + other.value, self.unit)

    @exact_dimensions
    def __sub__(self, other: Quantity) -> Quantity:
        if ABSOLUTE.get(self.unit) == other.unit:
            unit = self.unit
        else:
            self._same(other)
            unit = ABSOLUTE.get(self.unit, self.unit)
        return Quantity(self.value - other.value, unit)


@dataclass(frozen=True)
class Tolerance:
    minus: Decimal
    plus: Decimal

    def __post_init__(self):
        for name in ("minus", "plus"):
            magnitude = number(getattr(self, name))
            if magnitude < 0:
                raise UnitError("Tolerance magnitudes must be non-negative")
            object.__setattr__(self, name, magnitude)

    def bounds(self, nominal: Quantity) -> tuple[Quantity, Quantity]:
        unit = ABSOLUTE.get(nominal.unit, nominal.unit)
        return nominal - Quantity(self.minus, unit), nominal + Quantity(self.plus, unit)
