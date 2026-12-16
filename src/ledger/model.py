"""Ledger data model: the transaction value and the error a bad row raises."""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from decimal import Decimal

# Required columns, in the canonical order used in error messages.
COLUMNS = ("id", "date", "amount", "currency", "category", "memo")

# Currency codes a ledger may use (compared case-sensitively).
CURRENCIES = frozenset({"ILS", "USD", "EUR"})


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
    """A ledger that cannot be read, pointing at its physical line (header = 1)."""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(line, reason)
        self.line = line
        self.reason = reason

    def __str__(self) -> str:
        return f"line {self.line}: {self.reason}"
