"""Parse a CSV ledger into transactions, rejecting the first bad row by line number."""

from __future__ import annotations

import csv
import datetime
import os
import re
from collections.abc import Iterable, Iterator
from decimal import Decimal

from ledger.model import COLUMNS, CURRENCIES, LedgerError, Transaction

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# Plain decimal text only: no exponent, underscores, NaN or Infinity.
_AMOUNT_RE = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")
_BOM = "\ufeff"


def _is_blank(row: list[str]) -> bool:
    return not row or (len(row) == 1 and not row[0].strip())


def _records(lines: Iterable[str]) -> Iterator[tuple[int, list[str]]]:
    """Yield (first physical line, row) for every CSV record, blank ones included."""
    reader = csv.reader(lines)
    prev_end = 0
    while True:
        start = prev_end + 1
        try:
            row = next(reader)
        except StopIteration:
            return
        except csv.Error as exc:
            raise LedgerError(start, f"malformed CSV: {exc}") from exc
        prev_end = reader.line_num
        yield start, row


def _parse_date(text: str) -> datetime.date:
    if not _DATE_RE.fullmatch(text):
        raise ValueError(f"date '{text}' is not YYYY-MM-DD")
    try:
        return datetime.date(int(text[0:4]), int(text[5:7]), int(text[8:10]))
    except ValueError:
        raise ValueError(f"date '{text}' is not a calendar date") from None


def _parse_amount(text: str) -> Decimal:
    if not _AMOUNT_RE.fullmatch(text):
        raise ValueError(f"amount '{text}' is not a number")
    amount = Decimal(text)
    exponent = amount.as_tuple().exponent
    assert isinstance(exponent, int)  # finite by the regex above
    if -exponent > 2:
        raise ValueError(f"amount '{text}' has more than 2 decimal places")
    if amount == 0:
        raise ValueError("amount must not be zero")
    return amount


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines (e.g. an open file or StringIO).

    Raises LedgerError(line, reason) for the header or the first bad row.
    """
    records = _records(lines)

    first = next(records, None)
    if first is None or _is_blank(first[1]):
        raise LedgerError(1, "missing header")
    header = [name.strip() for name in first[1]]
    if header[0].startswith(_BOM):
        header[0] = header[0][len(_BOM):].strip()
    index: dict[str, int] = {}
    for position, name in enumerate(header):
        index.setdefault(name, position)
    missing = [name for name in COLUMNS if name not in index]
    if missing:
        raise LedgerError(1, "missing column(s): " + ", ".join(missing))

    transactions: list[Transaction] = []
    seen: dict[str, int] = {}
    for line, row in records:
        if _is_blank(row):
            continue
        if len(row) != len(header):
            raise LedgerError(line, f"expected {len(header)} fields, got {len(row)}")
        fields = {name: row[index[name]].strip() for name in COLUMNS}

        tx_id = fields["id"]
        if not tx_id:
            raise LedgerError(line, "empty id")
        if tx_id in seen:
            raise LedgerError(
                line, f"duplicate id '{tx_id}' (first seen on line {seen[tx_id]})"
            )
        try:
            date = _parse_date(fields["date"])
            amount = _parse_amount(fields["amount"])
        except ValueError as exc:
            raise LedgerError(line, str(exc)) from None
        currency = fields["currency"]
        if currency not in CURRENCIES:
            raise LedgerError(line, f"unknown currency '{currency}'")
        if not fields["category"]:
            raise LedgerError(line, "empty category")

        seen[tx_id] = line
        transactions.append(
            Transaction(
                id=tx_id,
                date=date,
                amount=amount,
                currency=currency,
                category=fields["category"],
                memo=fields["memo"],
            )
        )
    return transactions


def parse_csv(path: str | os.PathLike[str]) -> list[Transaction]:
    """Parse the UTF-8 CSV ledger at *path* (a leading BOM is ignored)."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return parse_lines(handle)
