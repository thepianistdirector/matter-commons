from decimal import Decimal

import pytest

from matter_commons.units import Quantity, UnitError


def test_offset_applies_only_to_absolute_values():
    hot = Quantity(70, "C")
    delta = Quantity(5, "delta_C")
    assert hot.to("K").value == Decimal("343.15")
    assert hot.to("K").to("C") == hot
    assert delta.to("delta_K") == Quantity(5, "delta_K")
    assert hot + delta == delta + hot == Quantity(75, "C")
    assert hot - Quantity(65, "C") == delta
    with pytest.raises(UnitError):
        hot + hot
    with pytest.raises(UnitError):
        delta.to("K")
    with pytest.raises(UnitError):
        hot + Quantity(5, "delta_K")


@pytest.mark.parametrize("name", ["deg", "V", "mA", "W", "mm", "in", "um"])
def test_explicit_units(name):
    assert Quantity(2, name) + Quantity(3, name) == Quantity(5, name)


@pytest.mark.parametrize("other", ["in", "W", "deg"])
def test_no_implicit_coercion(other):
    a, b = Quantity(1, "mm"), Quantity(1, other)
    with pytest.raises(UnitError):
        a < b
    with pytest.raises(UnitError):
        a == b
    with pytest.raises(UnitError):
        a + b
    assert Quantity(1, "in").to("mm").to("um") == Quantity(25400, "um")
    with pytest.raises(UnitError):
        a.to("V")


@pytest.mark.parametrize("value,unit", [(-1, "K"), (-300, "C")])
def test_absolute_zero_limit(value, unit):
    with pytest.raises(UnitError):
        Quantity(value, unit)
    assert Quantity(-1, "delta_K").value == -1
    assert Quantity(Decimal("-273.15"), "C").to("K").value == 0
