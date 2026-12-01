"""Monthly report over ledger transactions (ELCODE-1, t2)."""

from __future__ import annotations

import decimal
import re
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Iterable, Mapping

from ledger.model import Transaction

#: Fixed conversion rates, in ILS per unit of each currency. Never fetched.
RATES: Mapping[str, Decimal] = {
    "ILS": Decimal("1"),
    "USD": Decimal("3.70"),
    "EUR": Decimal("4.00"),
}

_MONTH_RE = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")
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
    categories: list[CategoryTotal] = field(default_factory=list)

    def to_dict(self) -> dict:
        """A JSON-ready dict; amounts are strings so no precision is lost."""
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


def _money(exact: Decimal) -> Decimal:
    """Round an exact sum once, to two places, half to even; never ``-0.00``."""
    rounded = exact.quantize(_CENT, rounding=ROUND_HALF_EVEN)
    return _ZERO if rounded == 0 else rounded


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    top: int | None = None,
    rates: Mapping[str, Decimal] = RATES,
) -> MonthlyReport:
    """Total one month (``YYYY-MM``) of ``transactions`` in ``base`` currency.

    Each amount is converted as ``amount * rates[currency] / rates[base]`` at
    full precision; every figure is the exact sum rounded once to two places
    with ROUND_HALF_EVEN. Categories are ordered by absolute total descending,
    ties by name, and cut to ``top`` when given. Caller errors raise
    ``ValueError``.
    """
    if not isinstance(month, str) or not _MONTH_RE.fullmatch(month):
        raise ValueError(f"month must be YYYY-MM with a month of 01-12, got {month!r}")
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top!r}")
    year, mon = int(month[:4]), int(month[5:])

    income = expense = net = Decimal(0)
    sums: dict[str, Decimal] = {}
    counts: dict[str, int] = {}
    count = 0
    with decimal.localcontext() as ctx:
        ctx.prec = 28
        ctx.rounding = ROUND_HALF_EVEN
        base_rate = Decimal(rates[base])
        for txn in transactions:
            if (txn.date.year, txn.date.month) != (year, mon):
                continue
            if txn.currency not in rates:
                raise ValueError(f"no rate for currency {txn.currency!r}")
            value = txn.amount * Decimal(rates[txn.currency]) / base_rate
            count += 1
            net += value
            if value > 0:
                income += value
            else:
                expense += value
            sums[txn.category] = sums.get(txn.category, Decimal(0)) + value
            counts[txn.category] = counts.get(txn.category, 0) + 1

        categories = sorted(
            (CategoryTotal(name, _money(total), counts[name]) for name, total in sums.items()),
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
