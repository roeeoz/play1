"""One function per conversion operation."""

import math

from unitconv.table import (
    ConversionError,
    IncompatibleUnitsError,
    category_of,
    factor,
    normalize_unit,
)

ABSOLUTE_ZERO_C = 273.15
# -459.67 f lands a few ulps below 0 k in floating point; it is absolute zero.
_ABSOLUTE_ZERO_TOLERANCE = 1e-9


def parse_value(text: str) -> float:
    """Parse a finite number: an int, a decimal or scientific notation."""
    stripped = text.strip()
    if not stripped:
        raise ConversionError("empty value")
    try:
        value = float(stripped)
    except ValueError:
        raise ConversionError(f"invalid number '{text}'") from None
    if not math.isfinite(value):
        raise ConversionError(f"invalid number '{text}': must be finite")
    return value


def _convert_linear(category: str, value: float, from_unit: str, to_unit: str) -> float:
    from_unit = normalize_unit(from_unit)
    to_unit = normalize_unit(to_unit)
    for unit in (from_unit, to_unit):
        actual = category_of(unit)
        if actual != category:
            raise IncompatibleUnitsError(f"'{unit}' is a {actual} unit, not a {category} unit")
    return value * factor(from_unit) / factor(to_unit)


def convert_length(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a length between two length units."""
    return _convert_linear("length", value, from_unit, to_unit)


def convert_mass(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a mass between two mass units."""
    return _convert_linear("mass", value, from_unit, to_unit)


def convert_volume(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a volume between two (US customary or metric) volume units."""
    return _convert_linear("volume", value, from_unit, to_unit)


def _to_kelvin(value: float, unit: str) -> float:
    if unit == "c":
        return value + ABSOLUTE_ZERO_C
    if unit == "f":
        return (value - 32) * 5 / 9 + ABSOLUTE_ZERO_C
    return value


def _from_kelvin(kelvin: float, unit: str) -> float:
    if unit == "c":
        return kelvin - ABSOLUTE_ZERO_C
    if unit == "f":
        return (kelvin - ABSOLUTE_ZERO_C) * 9 / 5 + 32
    return kelvin


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a temperature between c, f and k, through kelvin.

    A temperature below absolute zero (0 k) is rejected.
    """
    from_unit = normalize_unit(from_unit)
    to_unit = normalize_unit(to_unit)
    for unit in (from_unit, to_unit):
        actual = category_of(unit)
        if actual != "temperature":
            raise IncompatibleUnitsError(f"'{unit}' is a {actual} unit, not a temperature unit")
    kelvin = _to_kelvin(value, from_unit)
    if kelvin < -_ABSOLUTE_ZERO_TOLERANCE:
        raise ConversionError("temperature below absolute zero")
    if from_unit == to_unit:
        return value
    return _from_kelvin(max(kelvin, 0.0), to_unit)


def convert(value: float, from_unit: str, to_unit: str) -> tuple[str, float]:
    """Convert between any two units of the same category.

    Returns ``(category, result)``; ``-0.0`` is returned as ``0.0``.
    """
    from_unit = normalize_unit(from_unit)
    to_unit = normalize_unit(to_unit)
    from_category = category_of(from_unit)
    to_category = category_of(to_unit)
    if from_category != to_category:
        raise IncompatibleUnitsError(
            f"cannot convert {from_category} '{from_unit}' to {to_category} '{to_unit}'"
        )
    result = _CONVERTERS[from_category](value, from_unit, to_unit)
    return from_category, result + 0.0


_CONVERTERS = {
    "length": convert_length,
    "mass": convert_mass,
    "volume": convert_volume,
    "temperature": convert_temperature,
}


def format_number(x: float) -> str:
    """Format a number for the text output, to 12 significant digits."""
    return f"{x:.12g}"
