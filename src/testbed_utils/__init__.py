"""testbed_utils — a tiny, deliberately extendable text/date/number utility library.

This package exists as a fixture for deterministic coding-phase testing of the
Demerzel agent. Keep modules small and well-tested; canned tasks in README.md
target this code.
"""

from importlib import metadata as _metadata

from testbed_utils.dateutils import days_between, humanize_delta, is_weekend
from testbed_utils.hello import hello_world
from testbed_utils.invoiceutils import invoice_tax_total
from testbed_utils.numutils import mean, median, percentile
from testbed_utils.pdfutils import extract_fields
from testbed_utils.textutils import slugify, truncate, word_count

__all__ = [
    "days_between",
    "extract_fields",
    "hello_world",
    "humanize_delta",
    "invoice_tax_total",
    "is_weekend",
    "mean",
    "median",
    "percentile",
    "slugify",
    "truncate",
    "word_count",
]

# The version is written only in pyproject.toml; read it from the installed
# distribution's metadata.
try:
    __version__ = _metadata.version("testbed-utils")
except _metadata.PackageNotFoundError:
    __version__ = "0+unknown"
