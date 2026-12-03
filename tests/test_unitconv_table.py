import pytest

from unitconv.table import (
    CATEGORIES,
    LENGTH,
    MASS,
    VOLUME,
    ConversionError,
    UnknownUnitError,
    category_of,
    factor,
    normalize_unit,
    units_by_category,
)


def test_every_unit_is_in_exactly_one_category():
    seen = [unit for units in CATEGORIES.values() for unit in units]
    assert len(seen) == len(set(seen))
    for unit in seen:
        assert category_of(unit) in CATEGORIES


@pytest.mark.parametrize("table", [LENGTH, MASS, VOLUME])
def test_factors_are_positive(table):
    assert all(f > 0 for f in table.values())


@pytest.mark.parametrize("base", ["m", "kg", "l"])
def test_base_unit_factor_is_one(base):
    assert factor(base) == 1.0


@pytest.mark.parametrize("raw, expected", [(" KM ", "km"), ("Gal", "gal"), ("c", "c")])
def test_normalize_unit(raw, expected):
    assert normalize_unit(raw) == expected


@pytest.mark.parametrize("raw", ["", "   "])
def test_normalize_unit_rejects_empty(raw):
    with pytest.raises(ConversionError, match="empty unit"):
        normalize_unit(raw)


def test_category_of():
    assert category_of("mi") == "length"
    assert category_of("oz") == "mass"
    assert category_of("floz") == "volume"
    assert category_of("k") == "temperature"


def test_category_of_unknown_unit():
    with pytest.raises(UnknownUnitError, match="unknown unit 'xyz'"):
        category_of("xyz")


def test_unknown_unit_is_a_conversion_error():
    assert issubclass(UnknownUnitError, ConversionError)


def test_factor_values():
    assert factor("km") == 1000.0
    assert factor("lb") == 0.45359237
    assert factor("gal") == 3.785411784


def test_factor_rejects_temperature_unit_as_programming_error():
    with pytest.raises(ValueError) as info:
        factor("c")
    assert not isinstance(info.value, ConversionError)


def test_factor_unknown_unit():
    with pytest.raises(UnknownUnitError):
        factor("parsec")


def test_units_by_category():
    units = units_by_category()
    assert set(units) == {"length", "mass", "volume", "temperature"}
    assert units["temperature"] == ("c", "f", "k")
    assert "mi" in units["length"]
