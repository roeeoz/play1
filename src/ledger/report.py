"""Total one month of transactions by category, in a base currency."""

from __future__ import annotations

import decimal
import re
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Iterable, Mapping

from ledger.model import Transaction

#: Fixed exchange rates, in ILS per unit of each currency.
RATES: Mapping[str, Decimal] = {
    "ILS": Decimal("1"),
    "USD": Decimal("3.70"),
    "EUR": Decimal("4.00"),
}

_MONTH_RE = re.compile(r"\d{4}-(0[1-9]|1[0-2])", re.ASCII)
_CENT = Decimal("0.01")
_ZERO = Decimal("0.00")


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

    def to_dict(self) -> dict:
        """The report as plain JSON-ready values, amounts as strings."""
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


def validate_month(text: str) -> str:
    """Return ``text`` if it is ``YYYY-MM`` with a month of 01-12, else raise ValueError."""
    if not isinstance(text, str) or not _MONTH_RE.fullmatch(text):
        raise ValueError(f"month {text!r} is not YYYY-MM")
    return text


def _round(value: Decimal) -> Decimal:
    rounded = value.quantize(_CENT, rounding=ROUND_HALF_EVEN)
    return _ZERO if rounded == 0 else rounded


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    top: int | None = None,
    rates: Mapping[str, Decimal] = RATES,
) -> MonthlyReport:
    """Build the report of ``month`` (``YYYY-MM``) in currency ``base``.

    Each amount is converted at full precision, the exact values are summed,
    and every figure is then rounded once, half to even, to two places.
    """
    validate_month(month)
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top}")

    with decimal.localcontext() as ctx:
        ctx.prec = 50
        income = Decimal(0)
        expense = Decimal(0)
        count = 0
        totals: dict[str, Decimal] = {}
        counts: dict[str, int] = {}
        for t in transactions:
            if t.date.strftime("%Y-%m") != month:
                continue
            if t.currency not in rates:
                raise ValueError(f"no rate for currency '{t.currency}'")
            value = t.amount * Decimal(rates[t.currency]) / Decimal(rates[base])
            count += 1
            if value > 0:
                income += value
            else:
                expense += value
            totals[t.category] = totals.get(t.category, Decimal(0)) + value
            counts[t.category] = counts.get(t.category, 0) + 1

        categories = sorted(
            (CategoryTotal(name, _round(total), counts[name]) for name, total in totals.items()),
            key=lambda c: (-abs(c.total), c.name),
        )
        if top is not None:
            categories = categories[:top]
        return MonthlyReport(
            month=month,
            base=base,
            count=count,
            income=_round(income),
            expense=_round(expense),
            net=_round(income + expense),
            categories=categories,
        )
