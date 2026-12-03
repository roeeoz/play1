"""The conversion table: unit symbols, their categories and factors.

Linear categories map each unit symbol to its factor to the category's base
unit (length: metre, mass: kilogram, volume: litre). The factors are exact,
from the international and US customary definitions. Temperature is not
linear and is converted in :func:`unitconv.convert.convert_temperature`.
"""

LENGTH = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "yd": 0.9144,
    "mi": 1609.344,
}  # base: m

MASS = {
    "mg": 1e-6,
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "oz": 0.028349523125,
    "lb": 0.45359237,
}  # base: kg

VOLUME = {
    "ml": 0.001,
    "l": 1.0,
    "m3": 1000.0,
    "tsp": 0.00492892159375,
    "tbsp": 0.01478676478125,
    "floz": 0.0295735295625,
    "cup": 0.2365882365,
    "pt": 0.473176473,
    "qt": 0.946352946,
    "gal": 3.785411784,
}  # base: l (US customary)

TEMPERATURE_UNITS = ("c", "f", "k")

CATEGORIES = {
    "length": LENGTH,
    "mass": MASS,
    "volume": VOLUME,
    "temperature": TEMPERATURE_UNITS,
}


class ConversionError(ValueError):
    """Bad input from the user: the CLI reports it and exits with code 2."""


class UnknownUnitError(ConversionError):
    """A unit symbol that is not in the table."""


class IncompatibleUnitsError(ConversionError):
    """Two units from different categories, or from the wrong category."""


def normalize_unit(unit: str) -> str:
    """Strip whitespace and lowercase a unit symbol."""
    normalized = unit.strip().lower()
    if not normalized:
        raise ConversionError("empty unit")
    return normalized


def category_of(unit: str) -> str:
    """Return the category of a normalized unit symbol."""
    for category, units in CATEGORIES.items():
        if unit in units:
            return category
    raise UnknownUnitError(f"unknown unit '{unit}'")


def factor(unit: str) -> float:
    """Return a linear unit's factor to its category's base unit.

    A temperature unit has no factor; asking for one is a programming error,
    so it raises a plain ``ValueError``, not a ``ConversionError``.
    """
    category = category_of(unit)
    if category == "temperature":
        raise ValueError(f"temperature unit '{unit}' has no linear factor")
    return CATEGORIES[category][unit]


def units_by_category() -> dict[str, tuple[str, ...]]:
    """Return the unit symbols of each category, in table order."""
    return {category: tuple(units) for category, units in CATEGORIES.items()}
