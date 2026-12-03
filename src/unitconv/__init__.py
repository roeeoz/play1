"""Unit converter: length, mass, temperature and volume.

Run it as ``python -m unitconv VALUE FROM TO [--json]``. The conversion table
lives in :mod:`unitconv.table`, the conversions in :mod:`unitconv.convert`.
"""

from unitconv.convert import (
    convert,
    convert_length,
    convert_mass,
    convert_temperature,
    convert_volume,
    format_number,
    parse_value,
)
from unitconv.table import (
    ConversionError,
    IncompatibleUnitsError,
    UnknownUnitError,
    category_of,
    factor,
    normalize_unit,
    units_by_category,
)

__all__ = [
    "ConversionError",
    "IncompatibleUnitsError",
    "UnknownUnitError",
    "category_of",
    "convert",
    "convert_length",
    "convert_mass",
    "convert_temperature",
    "convert_volume",
    "factor",
    "format_number",
    "normalize_unit",
    "parse_value",
    "units_by_category",
]
