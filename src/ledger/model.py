"""Ledger model and CSV parser: turn ledger text into validated transactions."""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from os import PathLike

COLUMNS = ("id", "date", "amount", "currency", "category", "memo")
CURRENCIES = ("ILS", "USD", "EUR")

_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_AMOUNT_RE = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)")


class LedgerError(Exception):
    """A ledger row (or the header) that cannot be read, located by physical line."""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(f"line {line}: {reason}")
        self.line = line
        self.reason = reason


@dataclass(frozen=True)
class Transaction:
    """One validated ledger row."""

    id: str
    date: date
    amount: Decimal
    currency: str
    category: str
    memo: str


def _is_blank(row: list[str]) -> bool:
    return not row or (len(row) == 1 and not row[0].strip())


def _parse_date(text: str) -> date | str:
    if not _DATE_RE.fullmatch(text):
        return f"date '{text}' is not YYYY-MM-DD"
    try:
        return date(int(text[0:4]), int(text[5:7]), int(text[8:10]))
    except ValueError:
        return f"date '{text}' is not a calendar date"


def _parse_amount(text: str) -> Decimal | str:
    if not _AMOUNT_RE.fullmatch(text):
        return f"amount '{text}' is not a number"
    try:
        value = Decimal(text)
    except InvalidOperation:  # pragma: no cover - the regex admits only valid decimals
        return f"amount '{text}' is not a number"
    exponent = value.as_tuple().exponent
    if isinstance(exponent, int) and exponent < -2:
        return f"amount '{text}' has more than 2 decimal places"
    if value == 0:
        return "amount must not be zero"
    return value


def _ends_inside_quotes(raw: str) -> bool:
    """True if the raw text of one CSV record ends inside a quoted field.

    Mirrors the non-strict csv reader's states for the default dialect. Only
    an unterminated quote ends a record inside quotes: the reader then
    swallows the rest of the input into that one field.
    """
    state = "start"  # start of a field
    for ch in raw:
        if state == "start":
            state = "start" if ch == "," else "quoted" if ch == '"' else "plain"
        elif state == "quoted":
            if ch == '"':
                state = "quote"  # closing quote, or the first half of ""
        elif state == "quote":
            state = "quoted" if ch == '"' else "start" if ch == "," else "plain"
        elif ch == ",":  # plain
            state = "start"
    return state == "quoted"


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines.

    Raises LedgerError at the first bad header or row; its ``line`` is the
    physical line in the input (the header is line 1, blank lines count).
    """
    # The default (non-strict) reader, so whitespace after a closing quote is
    # kept in the field and then stripped, like any surrounding space. Each
    # record's raw text is collected to detect a quote that is never closed.
    raw_lines: list[str] = []

    def collect() -> Iterator[str]:
        for text in lines:
            raw_lines.append(text)
            yield text

    reader = csv.reader(collect())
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
        except csv.Error as error:
            # e.g. a field over csv's size limit, or a NUL byte on Python 3.10.
            raise LedgerError(line, f"malformed CSV: {error}") from None
        last_line = reader.line_num
        raw = "".join(raw_lines)
        raw_lines.clear()
        if _ends_inside_quotes(raw):
            # Otherwise every following row would vanish into this field.
            raise LedgerError(line, "unterminated quoted field")
        if header is None:
            if _is_blank(row):
                raise LedgerError(1, "missing header")
            names = [name.strip() for name in row]
            header = {}
            for index, name in enumerate(names):
                header.setdefault(name, index)
            missing = [name for name in COLUMNS if name not in header]
            if missing:
                raise LedgerError(1, "missing column(s): " + ", ".join(missing))
            width = len(row)
            continue
        if _is_blank(row):
            continue
        transactions.append(_parse_row(row, line, header, width, seen))
    if header is None:
        raise LedgerError(1, "missing header")
    return transactions


def _parse_row(
    row: list[str], line: int, header: dict[str, int], width: int, seen: dict[str, int]
) -> Transaction:
    if len(row) != width:
        raise LedgerError(line, f"expected {width} fields, got {len(row)}")
    field = {name: row[header[name]].strip() for name in COLUMNS}
    if not field["id"]:
        raise LedgerError(line, "empty id")
    when = _parse_date(field["date"])
    if isinstance(when, str):
        raise LedgerError(line, when)
    amount = _parse_amount(field["amount"])
    if isinstance(amount, str):
        raise LedgerError(line, amount)
    if field["currency"] not in CURRENCIES:
        raise LedgerError(line, f"unknown currency '{field['currency']}'")
    if not field["category"]:
        raise LedgerError(line, "empty category")
    if field["id"] in seen:
        raise LedgerError(
            line, f"duplicate id '{field['id']}' (first seen on line {seen[field['id']]})"
        )
    seen[field["id"]] = line
    return Transaction(
        id=field["id"],
        date=when,
        amount=amount,
        currency=field["currency"],
        category=field["category"],
        memo=field["memo"],
    )


def parse_csv(path: str | PathLike[str]) -> list[Transaction]:
    """Parse the ledger file at *path* (UTF-8, an optional BOM is ignored)."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return parse_lines(handle)
