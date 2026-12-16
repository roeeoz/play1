"""Monthly report: one month's transactions totalled by category in a base currency."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal

from ledger.model import Transaction

# Fixed conversion rates, in ILS per unit of each currency. Never fetched.
RATES: dict[str, Decimal] = {
    "ILS": Decimal("1"),
    "USD": Decimal("3.70"),
    "EUR": Decimal("4.00"),
}

MONTH_RE = re.compile(r"[0-9]{4}-(?:0[1-9]|1[0-2])")

_CENT = Decimal("0.01")
_ZERO = Decimal("0")


@dataclass(frozen=True)
class CategoryTotal:
    """A category's rounded total in the base currency and its transaction count."""

    name: str
    total: Decimal
    count: int


@dataclass(frozen=True)
class MonthlyReport:
    """Totals for one month; each figure is its exact sum rounded once, on its own."""

    month: str
    base: str
    count: int
    income: Decimal
    expense: Decimal
    net: Decimal
    categories: list[CategoryTotal] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-ready dict; amounts are strings so no precision is lost."""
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


def _money(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_EVEN)


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    *,
    top: int | None = None,
    rates: Mapping[str, Decimal] = RATES,
) -> MonthlyReport:
    """Total the transactions dated in *month* (``YYYY-MM``) in the *base* currency.

    Each amount is converted as ``amount * rates[currency] / rates[base]`` at full
    Decimal precision; sums are rounded once to cents with ROUND_HALF_EVEN.
    Categories are ordered by absolute total descending, then name; *top* keeps
    only the first N of them. Raises ValueError for a bad month, base or top.
    """
    if not isinstance(month, str) or not MONTH_RE.fullmatch(month):
        raise ValueError(f"month {month!r} is not YYYY-MM")
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top}")
    year, month_number = int(month[:4]), int(month[5:])

    count = 0
    income = expense = net = _ZERO
    totals: dict[str, Decimal] = {}
    counts: dict[str, int] = {}
    for tx in transactions:
        if (tx.date.year, tx.date.month) != (year, month_number):
            continue
        value = tx.amount * rates[tx.currency] / rates[base]
        count += 1
        net += value
        if value > 0:
            income += value
        else:
            expense += value
        totals[tx.category] = totals.get(tx.category, _ZERO) + value
        counts[tx.category] = counts.get(tx.category, 0) + 1

    categories = sorted(
        (CategoryTotal(name, _money(total), counts[name]) for name, total in totals.items()),
        key=lambda c: (-abs(c.total), c.name),
    )
    if top is not None:
        categories = categories[:top]
    return MonthlyReport(
        month=month,
        base=base,
        count=count,
        income=_money(income),
        expense=_money(expense),
        net=_money(net),
        categories=categories,
    )
