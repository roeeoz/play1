"""Parse a CSV ledger into transactions, failing on the first bad row."""

from __future__ import annotations

import csv
import datetime
import os
import re
from decimal import Decimal
from typing import Any, Iterable

from ledger.model import CURRENCIES, LedgerError, Transaction

COLUMNS = ("id", "date", "amount", "currency", "category", "memo")

_DATE_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_AMOUNT_RE = re.compile(r"-?[0-9]+(?:\.[0-9]+)?")


def parse_csv(path: str | os.PathLike[str]) -> list[Transaction]:
    """Parse the UTF-8 ledger file at ``path`` (a leading BOM is ignored)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return parse_lines(f)


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines.

    Raises ``LedgerError`` carrying the physical line number (the header is
    line 1 and blank lines count) of the first row that is not valid.
    """
    reader = csv.reader(lines, strict=True)
    header = _next_row(reader, 1)
    if header is None:
        raise LedgerError(1, "missing header")
    names = [name.strip() for name in header]
    index: dict[str, int] = {}
    for i, name in enumerate(names):
        index.setdefault(name, i)
    missing = [name for name in COLUMNS if name not in index]
    if missing:
        raise LedgerError(1, f"missing column(s): {', '.join(missing)}")

    transactions: list[Transaction] = []
    first_seen: dict[str, int] = {}
    while True:
        line = reader.line_num + 1
        row = _next_row(reader, line)
        if row is None:
            return transactions
        if not row or (len(row) == 1 and not row[0].strip()):
            continue
        try:
            transaction = _parse_row(row, len(header), index)
        except ValueError as exc:
            raise LedgerError(line, str(exc)) from None
        if transaction.id in first_seen:
            raise LedgerError(
                line,
                f"duplicate id '{transaction.id}' "
                f"(first seen on line {first_seen[transaction.id]})",
            )
        first_seen[transaction.id] = line
        transactions.append(transaction)


def _next_row(reader: Any, line: int) -> list[str] | None:
    """Read the row starting on ``line``, or ``None`` at the end of input.

    The reader is strict, so a quote left open does not swallow the rows
    after it: it ends the input with an error pointing at the row it opened.
    """
    try:
        return next(reader, None)
    except csv.Error as exc:
        raise LedgerError(line, f"malformed CSV: {exc}") from None


def _parse_row(row: list[str], width: int, index: dict[str, int]) -> Transaction:
    if len(row) != width:
        raise ValueError(f"expected {width} fields, got {len(row)}")
    field = {name: row[index[name]].strip() for name in COLUMNS}
    if not field["id"]:
        raise ValueError("empty id")
    date = _parse_date(field["date"])
    amount = _parse_amount(field["amount"])
    if field["currency"] not in CURRENCIES:
        raise ValueError(f"unknown currency '{field['currency']}'")
    if not field["category"]:
        raise ValueError("empty category")
    return Transaction(
        id=field["id"],
        date=date,
        amount=amount,
        currency=field["currency"],
        category=field["category"],
        memo=field["memo"],
    )


def _parse_date(text: str) -> datetime.date:
    match = _DATE_RE.fullmatch(text)
    if match is None:
        raise ValueError(f"date '{text}' is not YYYY-MM-DD")
    try:
        return datetime.date(*(int(part) for part in match.groups()))
    except ValueError:
        raise ValueError(f"date '{text}' is not a calendar date") from None


def _parse_amount(text: str) -> Decimal:
    if _AMOUNT_RE.fullmatch(text) is None:
        raise ValueError(f"amount '{text}' is not a number")
    amount = Decimal(text)
    if amount.as_tuple().exponent < -2:
        raise ValueError(f"amount '{text}' has more than 2 decimal places")
    if amount == 0:
        raise ValueError("amount must not be zero")
    return amount
