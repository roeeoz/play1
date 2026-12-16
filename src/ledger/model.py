"""Ledger model and CSV parsing (ELCODE-1, work item t1)."""

from __future__ import annotations

import csv
import datetime
import re
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from os import PathLike

CURRENCIES = ("ILS", "USD", "EUR")
COLUMNS = ("id", "date", "amount", "currency", "category", "memo")

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_AMOUNT_RE = re.compile(r"[+-]?[0-9]+(?:\.([0-9]+))?")


@dataclass(frozen=True)
class Transaction:
    """One ledger row. ``amount`` is positive for income, negative for expense."""

    id: str
    date: datetime.date
    amount: Decimal
    currency: str
    category: str
    memo: str


class LedgerError(Exception):
    """A ledger file that cannot be parsed, pointing at its physical line."""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(line, reason)
        self.line = line
        self.reason = reason

    def __str__(self) -> str:
        return f"line {self.line}: {self.reason}"


def parse_csv(path: str | PathLike[str]) -> list[Transaction]:
    """Parse the ledger file at ``path`` (UTF-8, optional BOM)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return parse_lines(f)


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines.

    Raises ``LedgerError`` at the first row that cannot become a transaction,
    naming the physical line the row starts on (a quoted field may span lines).
    """
    # skipinitialspace: a quoted field may follow padding (`a, "b, c"`).
    # strict: a quote left open to the end of the input, or text after a
    # closing quote, is an error instead of silently swallowing later rows.
    reader = csv.reader(lines, skipinitialspace=True, strict=True)
    header = _next_record(reader, 1)
    if header is None or _is_blank(header):
        raise LedgerError(1, "missing header")

    index: dict[str, int] = {}
    for i, name in enumerate(header):
        index.setdefault(name.strip(), i)
    missing = [name for name in COLUMNS if name not in index]
    if missing:
        raise LedgerError(1, "missing column(s): " + ", ".join(missing))

    transactions: list[Transaction] = []
    seen: dict[str, int] = {}
    while True:
        line = reader.line_num + 1  # the row starts right after the last one
        row = _next_record(reader, line)
        if row is None:
            break
        if _is_blank(row):
            continue
        if len(row) != len(header):
            raise LedgerError(line, f"expected {len(header)} fields, got {len(row)}")
        fields = {name: row[index[name]].strip() for name in COLUMNS}
        transaction = _to_transaction(fields, line)
        first = seen.setdefault(transaction.id, line)
        if first != line:
            raise LedgerError(
                line, f"duplicate id '{transaction.id}' (first seen on line {first})"
            )
        transactions.append(transaction)
    return transactions


def _next_record(reader, line: int) -> list[str] | None:
    """The reader's next record, or None at the end; malformed CSV is a LedgerError."""
    try:
        return next(reader, None)
    except csv.Error as e:
        raise LedgerError(line, f"malformed CSV: {e}") from None


def _is_blank(row: list[str]) -> bool:
    return not row or (len(row) == 1 and not row[0].strip())


def _to_transaction(fields: dict[str, str], line: int) -> Transaction:
    id_ = fields["id"]
    if not id_:
        raise LedgerError(line, "empty id")

    raw_date = fields["date"]
    if not _DATE_RE.fullmatch(raw_date):
        raise LedgerError(line, f"date '{raw_date}' is not YYYY-MM-DD")
    year, month, day = (int(part) for part in raw_date.split("-"))
    try:
        date = datetime.date(year, month, day)
    except ValueError:
        raise LedgerError(line, f"date '{raw_date}' is not a calendar date") from None

    raw_amount = fields["amount"]
    match = _AMOUNT_RE.fullmatch(raw_amount)
    if not match:
        raise LedgerError(line, f"amount '{raw_amount}' is not a number")
    fraction = match.group(1)
    if fraction is not None and len(fraction) > 2:
        raise LedgerError(line, f"amount '{raw_amount}' has more than 2 decimal places")
    amount = Decimal(raw_amount)
    if amount == 0:
        raise LedgerError(line, "amount must not be zero")

    currency = fields["currency"]
    if currency not in CURRENCIES:
        raise LedgerError(line, f"unknown currency '{currency}'")

    category = fields["category"]
    if not category:
        raise LedgerError(line, "empty category")

    return Transaction(id_, date, amount, currency, category, fields["memo"])
