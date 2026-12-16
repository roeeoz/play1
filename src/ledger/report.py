"""Total one month of transactions by category in a base currency."""

from __future__ import annotations

import re
import types
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any, Iterable, Mapping

from ledger.model import Transaction

# Fixed exchange rates, in ILS per unit of each currency; never fetched.
RATES: Mapping[str, Decimal] = types.MappingProxyType(
    {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}
)

_MONTH_RE = re.compile(r"[0-9]{4}-(?:0[1-9]|1[0-2])")
_CENT = Decimal("0.01")


@dataclass(frozen=True)
class CategoryTotal:
    name: str
    total: Decimal
    count: int


@dataclass(frozen=True)
class MonthlyReport:
    month: str
    base: str
    count: int
    income: Decimal
    expense: Decimal
    net: Decimal
    categories: list[CategoryTotal]

    def to_dict(self) -> dict[str, Any]:
        """Return the report as JSON-ready data, amounts as exact strings."""
        return {
            "month": self.month,
            "base": self.base,
            "count": self.count,
            "income": str(self.income),
            "expense": str(self.expense),
            "net": str(self.net),
            "categories": [
                {"name": c.name, "total": str(c.total), "count": c.count}
                for c in self.categories
            ],
        }


def validate_month(month: object) -> str:
    """Return ``month`` if it is ``YYYY-MM`` with a month of 01-12."""
    if not isinstance(month, str) or _MONTH_RE.fullmatch(month) is None:
        raise ValueError(f"month {month!r} is not YYYY-MM")
    return month


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    top: int | None = None,
    rates: Mapping[str, Decimal] | None = None,
) -> MonthlyReport:
    """Build the report of ``month`` (``YYYY-MM``) in currency ``base``.

    Amounts are converted at full precision and summed exactly; each figure
    is then rounded once, on its own, to cents with ``ROUND_HALF_EVEN``.
    ``top`` keeps only the largest categories; the totals cover them all.
    """
    validate_month(month)
    if rates is None:
        rates = RATES
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top}")

    count = 0
    income = expense = net = Decimal(0)
    sums: dict[str, Decimal] = {}
    counts: dict[str, int] = {}
    for t in transactions:
        if f"{t.date.year:04d}-{t.date.month:02d}" != month:
            continue
        value = t.amount * rates[t.currency] / rates[base]
        count += 1
        net += value
        if value > 0:
            income += value
        else:
            expense += value
        sums[t.category] = sums.get(t.category, Decimal(0)) + value
        counts[t.category] = counts.get(t.category, 0) + 1

    categories = sorted(
        (
            CategoryTotal(name, _round(total), counts[name])
            for name, total in sums.items()
        ),
        key=lambda c: (-abs(c.total), c.name),
    )
    return MonthlyReport(
        month=month,
        base=base,
        count=count,
        income=_round(income),
        expense=_round(expense),
        net=_round(net),
        categories=categories[:top],
    )


def _round(value: Decimal) -> Decimal:
    rounded = value.quantize(_CENT, rounding=ROUND_HALF_EVEN)
    # A sum a fraction of a cent below zero would otherwise read "-0.00".
    return rounded.copy_abs() if rounded == 0 else rounded
