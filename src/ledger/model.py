"""The ledger's data model."""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from decimal import Decimal

#: The columns a ledger's header must name, in canonical order.
COLUMNS = ("id", "date", "amount", "currency", "category", "memo")

#: The currencies a ledger row may use (compared case-sensitively).
CURRENCIES = ("ILS", "USD", "EUR")


@dataclass(frozen=True)
class Transaction:
    """One ledger row: positive amounts are income, negative are expense."""

    id: str
    date: datetime.date
    amount: Decimal
    currency: str
    category: str
    memo: str


class LedgerError(Exception):
    """A ledger file that cannot be read, pointing at its physical line."""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(line, reason)
        self.line = line
        self.reason = reason

    def __str__(self) -> str:
        return f"line {self.line}: {self.reason}"
