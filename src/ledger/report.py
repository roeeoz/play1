"""Monthly report over ledger transactions (ELCODE-1, work item t2)."""

from __future__ import annotations

import decimal
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal

from ledger.model import Transaction

# Fixed exchange rates, in ILS per unit of the currency. Never fetched.
RATES: Mapping[str, Decimal] = {
    "ILS": Decimal("1"),
    "USD": Decimal("3.70"),
    "EUR": Decimal("4.00"),
}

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

    def to_dict(self) -> dict:
        """JSON-ready form; amounts are strings so no precision is lost."""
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


def is_month(text: str) -> bool:
    """True when ``text`` is ``YYYY-MM`` with a month of 01-12."""
    return _MONTH_RE.fullmatch(text) is not None


def monthly_report(
    transactions: Iterable[Transaction],
    month: str,
    base: str = "ILS",
    top: int | None = None,
    rates: Mapping[str, Decimal] = RATES,
) -> MonthlyReport:
    """Total one month's transactions by category, converted to ``base``.

    Each amount is converted at full precision and summed exactly; every
    reported figure is then rounded once, on its own, half to even.
    Raises ``ValueError`` for a bad ``month``, ``base`` or ``top``.
    """
    if not isinstance(month, str) or not is_month(month):
        raise ValueError(f"month must be YYYY-MM with a month of 01-12, got {month!r}")
    if base not in rates:
        raise ValueError(f"unknown base currency {base!r}")
    if top is not None and top < 1:
        raise ValueError(f"top must be at least 1, got {top!r}")

    count = 0
    income = expense = Decimal(0)
    sums: dict[str, Decimal] = {}
    counts: dict[str, int] = {}
    with decimal.localcontext() as ctx:
        ctx.prec = 28
        ctx.rounding = ROUND_HALF_EVEN
        for t in transactions:
            if f"{t.date:%Y-%m}" != month:
                continue
            value = t.amount * rates[t.currency] / rates[base]
            count += 1
            if value > 0:
                income += value
            else:
                expense += value
            sums[t.category] = sums.get(t.category, Decimal(0)) + value
            counts[t.category] = counts.get(t.category, 0) + 1
        net = income + expense

        categories = [
            CategoryTotal(name, _round(total), counts[name]) for name, total in sums.items()
        ]
        categories.sort(key=lambda c: (-abs(c.total), c.name))
        if top is not None:
            categories = categories[:top]
        return MonthlyReport(
            month, base, count, _round(income), _round(expense), _round(net), categories
        )


def _round(value: Decimal) -> Decimal:
    return value.quantize(_CENT, ROUND_HALF_EVEN)
