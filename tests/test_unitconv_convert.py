import math

import pytest

from unitconv.convert import (
    convert,
    convert_length,
    convert_mass,
    convert_temperature,
    convert_volume,
    format_number,
    parse_value,
)
from unitconv.table import ConversionError, IncompatibleUnitsError, UnknownUnitError

# --- known values -----------------------------------------------------------


@pytest.mark.parametrize(
    "func, value, src, dst, expected",
    [
        (convert_length, 1, "km", "m", 1000),
        (convert_length, 1, "mi", "km", 1.609344),
        (convert_length, 12, "in", "ft", 1),
        (convert_length, 3, "ft", "yd", 1),
        (convert_mass, 1, "lb", "g", 453.59237),
        (convert_mass, 16, "oz", "lb", 1),
        (convert_mass, 1, "t", "kg", 1000),
        (convert_volume, 1, "gal", "l", 3.785411784),
        (convert_volume, 3, "tsp", "tbsp", 1),
        (convert_volume, 1, "m3", "l", 1000),
        (convert_volume, 2, "cup", "pt", 1),
        (convert_volume, 4, "qt", "gal", 1),
    ],
)
def test_known_linear_values(func, value, src, dst, expected):
    assert func(value, src, dst) == pytest.approx(expected)


# --- linear edge cases --------------------------------------------------------


@pytest.mark.parametrize(
    "func, unit", [(convert_length, "ft"), (convert_mass, "oz"), (convert_volume, "cup")]
)
def test_identity_conversion(func, unit):
    assert func(7.25, unit, unit) == 7.25


@pytest.mark.parametrize(
    "func, src, dst", [(convert_length, "km", "mi"), (convert_mass, "kg", "lb"), (convert_volume, "l", "gal")]
)
def test_zero(func, src, dst):
    assert func(0, src, dst) == 0


def test_very_large_and_very_small_values():
    assert convert_length(1e300, "km", "m") == pytest.approx(1e303)
    assert convert_mass(1e-300, "kg", "g") == pytest.approx(1e-297)


@pytest.mark.parametrize(
    "func, src, dst",
    [(convert_length, "mi", "cm"), (convert_mass, "oz", "mg"), (convert_volume, "floz", "ml")],
)
def test_round_trip(func, src, dst):
    assert func(func(3.7, src, dst), dst, src) == pytest.approx(3.7)


def test_negative_values_are_accepted():
    assert convert_length(-1, "km", "m") == -1000
    assert convert_mass(-2, "kg", "g") == -2000
    assert convert_volume(-1, "l", "ml") == pytest.approx(-1000)


@pytest.mark.parametrize(
    "func, src, dst",
    [
        (convert_length, "km", "kg"),
        (convert_length, "c", "m"),
        (convert_mass, "kg", "l"),
        (convert_volume, "l", "m"),
        (convert_temperature, "c", "m"),
        (convert_temperature, "kg", "k"),
    ],
)
def test_category_functions_reject_other_categories(func, src, dst):
    with pytest.raises(IncompatibleUnitsError):
        func(1, src, dst)


def test_category_function_rejects_unknown_unit():
    with pytest.raises(UnknownUnitError):
        convert_length(1, "km", "furlong")


def test_units_are_case_insensitive():
    assert convert_length(1, "KM", " M ") == 1000
    assert convert_temperature(100, "C", "F") == pytest.approx(212)


# --- temperature --------------------------------------------------------------


@pytest.mark.parametrize(
    "value, src, dst, expected",
    [
        (0, "c", "f", 32),
        (100, "c", "f", 212),
        (-40, "c", "f", -40),
        (-40, "f", "c", -40),
        (0, "k", "c", -273.15),
        (32, "f", "k", 273.15),
        (300, "k", "f", 80.33),
        (25, "c", "c", 25),
    ],
)
def test_temperature_known_values(value, src, dst, expected):
    assert convert_temperature(value, src, dst) == pytest.approx(expected)


@pytest.mark.parametrize("value, unit", [(-273.15, "c"), (-459.67, "f"), (0, "k")])
def test_absolute_zero_is_accepted(value, unit):
    assert convert_temperature(value, unit, "k") == pytest.approx(0)
    assert convert_temperature(value, unit, unit) == value


@pytest.mark.parametrize(
    "value, unit, dst", [(-273.16, "c", "f"), (-460, "f", "c"), (-0.001, "k", "c"), (-300, "c", "c")]
)
def test_below_absolute_zero_is_rejected(value, unit, dst):
    with pytest.raises(ConversionError, match="below absolute zero"):
        convert_temperature(value, unit, dst)


# --- generic convert ------------------------------------------------------------


def test_convert_returns_category_and_result():
    assert convert(5, "km", "m") == ("length", 5000)
    assert convert(1, "lb", "oz") == ("mass", pytest.approx(16))
    assert convert(1, "l", "ml") == ("volume", pytest.approx(1000))
    assert convert(0, "c", "f") == ("temperature", pytest.approx(32))


def test_convert_rejects_cross_category():
    with pytest.raises(IncompatibleUnitsError, match="cannot convert length 'km' to mass 'kg'"):
        convert(1, "km", "KG")


def test_convert_rejects_unknown_unit():
    with pytest.raises(UnknownUnitError):
        convert(1, "km", "xyz")


def test_convert_normalizes_negative_zero():
    _, result = convert(-0.0, "m", "cm")
    assert result == 0.0
    assert math.copysign(1, result) == 1


# --- parse_value -------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected", [("1e3", 1000.0), ("-2.5", -2.5), (" 7 ", 7.0), ("0", 0.0), ("-40", -40.0)]
)
def test_parse_value(text, expected):
    assert parse_value(text) == expected


@pytest.mark.parametrize("text", ["", "  ", "abc", "nan", "inf", "-inf", "1,5", "1e400"])
def test_parse_value_rejects_bad_input(text):
    with pytest.raises(ConversionError):
        parse_value(text)


def test_parse_value_message_names_the_input():
    with pytest.raises(ConversionError, match="invalid number 'abc'"):
        parse_value("abc")


# --- format_number --------------------------------------------------------------------


@pytest.mark.parametrize(
    "x, expected", [(0.1 + 0.2, "0.3"), (212.0, "212"), (3.5, "3.5"), (-3000.0, "-3000"), (1e20, "1e+20")]
)
def test_format_number(x, expected):
    assert format_number(x) == expected
