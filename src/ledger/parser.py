"""Parse a CSV ledger into transactions, stopping at the first bad row."""

from __future__ import annotations

import csv
import datetime
import os
import re
from decimal import Decimal
from typing import Iterable, Iterator

from ledger.model import COLUMNS, CURRENCIES, LedgerError, Transaction

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
_AMOUNT_RE = re.compile(r"[+-]?\d+(\.\d+)?", re.ASCII)


def _is_blank(record: list[str]) -> bool:
    """An empty or whitespace-only line; a line of empty fields is not blank."""
    return not record or (len(record) == 1 and not record[0].strip())


def _rstrip_lines(lines: Iterable[str]) -> Iterator[str]:
    """Drop trailing spaces/tabs from each physical line, keeping its line end.

    Lets a quoted field followed by trailing spaces (``"a, b"  ``) pass the
    strict reader, as fields are trimmed anyway. One line in, one line out,
    so line numbers are unchanged.
    """
    for text in lines:
        body = text.rstrip("\r\n")
        yield body.rstrip(" \t") + text[len(body):]


def parse_csv(path: str | os.PathLike[str]) -> list[Transaction]:
    """Parse the ledger file at ``path`` (UTF-8, with or without a BOM)."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return parse_lines(handle)


def parse_lines(lines: Iterable[str]) -> list[Transaction]:
    """Parse ledger text given as an iterable of lines.

    Raises ``LedgerError(line, reason)`` at the first bad row, ``line`` being
    the physical line the record starts on (blank lines count).
    """
    # strict: a malformed record (such as a quote never closed) raises
    # instead of silently swallowing the rows that follow it.
    reader = csv.reader(_rstrip_lines(lines), strict=True)
    header: dict[str, int] | None = None
    width = 0
    seen: dict[str, int] = {}
    transactions: list[Transaction] = []

    while True:
        line = reader.line_num + 1
        try:
            record = next(reader)
        except StopIteration:
            break
        except csv.Error as error:
            raise LedgerError(line, f"malformed CSV: {error}") from None
        if _is_blank(record):
            continue
        if header is None:
            names = [cell.strip() for cell in record]
            names[0] = names[0].lstrip("\ufeff").strip()
            missing = [c for c in COLUMNS if c not in names]
            if missing:
                raise LedgerError(line, f"missing column(s): {', '.join(missing)}")
            header = {c: names.index(c) for c in COLUMNS}
            width = len(names)
            continue
        transactions.append(_parse_row(record, line, header, width, seen))

    if header is None:
        raise LedgerError(1, "missing header")
    return transactions


def _parse_row(
    record: list[str],
    line: int,
    header: dict[str, int],
    width: int,
    seen: dict[str, int],
) -> Transaction:
    if len(record) != width:
        raise LedgerError(line, f"expected {width} fields, got {len(record)}")
    field = {name: record[index].strip() for name, index in header.items()}

    tx_id = field["id"]
    if not tx_id:
        raise LedgerError(line, "empty id")

    date_text = field["date"]
    if not _DATE_RE.fullmatch(date_text):
        raise LedgerError(line, f"date '{date_text}' is not YYYY-MM-DD")
    try:
        date = datetime.date.fromisoformat(date_text)
    except ValueError:
        raise LedgerError(line, f"date '{date_text}' is not a calendar date") from None

    amount_text = field["amount"]
    match = _AMOUNT_RE.fullmatch(amount_text)
    if not match:
        raise LedgerError(line, f"amount '{amount_text}' is not a number")
    fraction = match.group(1)
    if fraction is not None and len(fraction) - 1 > 2:
        raise LedgerError(line, f"amount '{amount_text}' has more than 2 decimal places")
    amount = Decimal(amount_text)
    if amount == 0:
        raise LedgerError(line, "amount must not be zero")

    currency = field["currency"]
    if currency not in CURRENCIES:
        raise LedgerError(line, f"unknown currency '{currency}'")

    category = field["category"]
    if not category:
        raise LedgerError(line, "empty category")

    if tx_id in seen:
        raise LedgerError(line, f"duplicate id '{tx_id}' (first seen on line {seen[tx_id]})")
    seen[tx_id] = line

    return Transaction(
        id=tx_id,
        date=date,
        amount=amount,
        currency=currency,
        category=category,
        memo=field["memo"],
    )
