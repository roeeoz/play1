"""Ledger model and CSV parsing (ELCODE-1, t1)."""

from __future__ import annotations

import csv
import datetime
import re
from dataclasses import dataclass
from decimal import Decimal
from os import PathLike
from typing import Iterable

CURRENCIES = ("ILS", "USD", "EUR")
COLUMNS = ("id", "date", "amount", "currency", "category", "memo")

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_AMOUNT_RE = re.compile(r"[+-]?[0-9]+(?:\.([0-9]+))?")
_BOM = "\ufeff"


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
    """A ledger row or header that cannot be read, pointed at by its line."""

    def __init__(self, line: int, reason: str) -> None:
        self.line = line
        self.reason = reason
        super().__init__(f"line {line}: {reason}")


def parse_csv(path: str | PathLike[str]) -> list[Transaction]:
    """Parse the ledger file at ``path`` (UTF-8, an optional BOM is ignored)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return parse_lines(f)


def _is_blank(row: list[str]) -> bool:
    return not row or (len(row) == 1 and row[0].strip() == "")


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines.

    Raises ``LedgerError`` at the first header or row that cannot be read,
    naming its physical line (the first line of the file is line 1; blank
    lines count).
    """
    reader = csv.reader(lines)
    header: dict[str, int] | None = None
    width = 0
    seen: dict[str, int] = {}
    transactions: list[Transaction] = []
    last_line = 0
    while True:
        line = last_line + 1
        try:
            row = next(reader)
        except StopIteration:
            break
        except csv.Error as e:  # e.g. a NUL byte on Python < 3.11
            raise LedgerError(line, f"malformed CSV: {e}") from None
        last_line = reader.line_num
        if _is_blank(row):
            continue
        if header is None:
            header, width = _read_header(row, line)
            continue
        transactions.append(_read_row(row, line, header, width, seen))
    if header is None:
        raise LedgerError(1, "missing header")
    return transactions


def _read_header(row: list[str], line: int) -> tuple[dict[str, int], int]:
    names = [name.strip() for name in row]
    names[0] = names[0].lstrip(_BOM).strip()
    index: dict[str, int] = {}
    for position, name in enumerate(names):
        index.setdefault(name, position)
    missing = [name for name in COLUMNS if name not in index]
    if missing:
        raise LedgerError(line, "missing column(s): " + ", ".join(missing))
    return {name: index[name] for name in COLUMNS}, len(row)


def _read_row(
    row: list[str],
    line: int,
    header: dict[str, int],
    width: int,
    seen: dict[str, int],
) -> Transaction:
    if len(row) != width:
        raise LedgerError(line, f"expected {width} fields, got {len(row)}")
    field = {name: row[position].strip() for name, position in header.items()}

    txn_id = field["id"]
    if txn_id == "":
        raise LedgerError(line, "empty id")
    if txn_id in seen:
        raise LedgerError(
            line, f"duplicate id '{txn_id}' (first seen on line {seen[txn_id]})"
        )
    seen[txn_id] = line

    return Transaction(
        id=txn_id,
        date=_parse_date(field["date"], line),
        amount=_parse_amount(field["amount"], line),
        currency=_parse_currency(field["currency"], line),
        category=_parse_category(field["category"], line),
        memo=field["memo"],
    )


def _parse_date(text: str, line: int) -> datetime.date:
    if not _DATE_RE.fullmatch(text):
        raise LedgerError(line, f"date '{text}' is not YYYY-MM-DD")
    try:
        return datetime.date(int(text[0:4]), int(text[5:7]), int(text[8:10]))
    except ValueError:
        raise LedgerError(line, f"date '{text}' is not a calendar date") from None


def _parse_amount(text: str, line: int) -> Decimal:
    match = _AMOUNT_RE.fullmatch(text)
    if not match:
        raise LedgerError(line, f"amount '{text}' is not a number")
    fraction = match.group(1)
    if fraction is not None and len(fraction) > 2:
        raise LedgerError(line, f"amount '{text}' has more than 2 decimal places")
    amount = Decimal(text)
    if amount == 0:
        raise LedgerError(line, "amount must not be zero")
    return amount


def _parse_currency(text: str, line: int) -> str:
    if text not in CURRENCIES:
        raise LedgerError(line, f"unknown currency '{text}'")
    return text


def _parse_category(text: str, line: int) -> str:
    if text == "":
        raise LedgerError(line, "empty category")
    return text
