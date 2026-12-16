"""Monthly report: total one month of transactions by category in a base currency."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext

from ledger.model import Transaction

RATES: Mapping[str, Decimal] = {
    "ILS": Decimal("1"),
    "USD": Decimal("3.70"),
    "EUR": Decimal("4.00"),
}
"""Fixed exchange rates, in ILS per unit of each currency."""

_MONTH_RE = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")
_CENT = Decimal("0.01")


def parse_month(text: object) -> tuple[int, int]:
    """Return (year, month) for a ``YYYY-MM`` string, else raise ValueError."""
    if not isinstance(text, str) or not _MONTH_RE.fullmatch(text):
        raise ValueError(f"month {text!r} is not YYYY-MM")
    return int(text[:4]), int(text[5:])


@dataclass(frozen=True)
class CategoryTotal:
    """One category's rounded total and number of transactions."""

    name: str
    total: Decimal
    count: int


@dataclass(frozen=True)
class Report:
    """A month's totals in a base currency."""

    month: str
    base: str
    count: int
    income: Decimal
    expense: Decimal
    net: Decimal
    categories: list[CategoryTotal]

    def to_dict(self) -> dict[str, object]:
        """Return the report as JSON-ready data, amounts as strings."""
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


def _round(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_EVEN)


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    *,
    rates: Mapping[str, Decimal] = RATES,
    top: int | None = None,
) -> Report:
    """Total the transactions dated in *month* (``YYYY-MM``) in currency *base*.

    Each amount is converted at full precision as
    ``amount * rates[currency] / rates[base]``; every figure is then the exact
    sum rounded once to two places, half to even. ``top`` keeps only the
    largest categories (by absolute total); the totals always cover the month.
    """
    year, month_number = parse_month(month)
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top}")

    income = expense = net = Decimal(0)
    sums: dict[str, Decimal] = {}
    counts: dict[str, int] = {}
    count = 0
    # A fresh context (not a copy of the caller's) so the caller's precision,
    # rounding and traps cannot change the figures.
    with localcontext(Context(prec=50, rounding=ROUND_HALF_EVEN)):
        divisor = Decimal(rates[base])
        for t in transactions:
            if t.date.year != year or t.date.month != month_number:
                continue
            value = t.amount * Decimal(rates[t.currency]) / divisor
            count += 1
            net += value
            if value > 0:
                income += value
            else:
                expense += value
            sums[t.category] = sums.get(t.category, Decimal(0)) + value
            counts[t.category] = counts.get(t.category, 0) + 1
        categories = sorted(
            (CategoryTotal(name, _round(total), counts[name]) for name, total in sums.items()),
            key=lambda c: (-abs(c.total), c.name),
        )
        income, expense, net = _round(income), _round(expense), _round(net)
    if top is not None:
        categories = categories[:top]
    return Report(month, base, count, income, expense, net, categories)
