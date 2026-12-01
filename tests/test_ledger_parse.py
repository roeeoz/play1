"""ELCODE-1 t1: ledger model and CSV parsing (scenarios 1-8)."""

import dataclasses
import datetime
import io
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ledger"
HEADER = "id,date,amount,currency,category,memo\n"


def parse_text(text):
    return parse_lines(io.StringIO(text))


def test_sample_parses_in_file_order():
    txns = parse_csv(FIXTURES / "sample.csv")
    assert [t.id for t in txns] == [f"t00{i}" for i in range(1, 10)]
    assert all(isinstance(t, Transaction) for t in txns)
    first, salary = txns[0], txns[1]
    assert first == Transaction(
        id="t001",
        date=datetime.date(2026, 2, 27),
        amount=Decimal("-99.99"),
        currency="ILS",
        category="groceries",
        memo="end of February shop",
    )
    assert isinstance(salary.date, datetime.date)
    assert isinstance(salary.amount, Decimal)
    assert str(salary.amount) == "12000.00"
    assert txns[4].memo == "invoice 17, logo work"
    assert sum(1 for t in txns if (t.date.year, t.date.month) == (2026, 3)) == 7


def test_transaction_is_frozen():
    txn = parse_csv(FIXTURES / "sample.csv")[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        txn.amount = Decimal("1")


def test_header_order_is_free_fields_are_stripped_extra_columns_ignored():
    text = (
        " memo , category,currency,amount,date,id,extra\n"
        "  lunch  , food ,  USD , -12.50 , 2026-03-04 ,  x1  , ignored\n"
    )
    assert parse_text(text) == [
        Transaction(
            id="x1",
            date=datetime.date(2026, 3, 4),
            amount=Decimal("-12.50"),
            currency="USD",
            category="food",
            memo="lunch",
        )
    ]


def test_bom_blank_lines_and_quoted_memo():
    txns = parse_csv(FIXTURES / "bom_blank.csv")
    assert [t.id for t in txns] == ["b1", "b2"]
    assert txns[0].memo == ""
    assert txns[1].memo == "coffee, beans"


def test_header_only_is_empty():
    assert parse_text(HEADER) == []
    assert parse_text(HEADER.rstrip("\n")) == []


def _error(text):
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    return info.value


GOOD = "g1,2026-03-01,10.00,ILS,food,ok\n"


@pytest.mark.parametrize(
    "row, reason",
    [
        ("r,2026-3-1,1.00,ILS,food,", "date '2026-3-1' is not YYYY-MM-DD"),
        ("r,2026-02-30,1.00,ILS,food,", "date '2026-02-30' is not a calendar date"),
        ("r,2026-03-01,abc,ILS,food,", "amount 'abc' is not a number"),
        ("r,2026-03-01,NaN,ILS,food,", "amount 'NaN' is not a number"),
        ("r,2026-03-01,Infinity,ILS,food,", "amount 'Infinity' is not a number"),
        ("r,2026-03-01,1e3,ILS,food,", "amount '1e3' is not a number"),
        ("r,2026-03-01,,ILS,food,", "amount '' is not a number"),
        ("r,2026-03-01,1.505,ILS,food,", "amount '1.505' has more than 2 decimal places"),
        ("r,2026-03-01,0.00,ILS,food,", "amount must not be zero"),
        ("r,2026-03-01,-0,ILS,food,", "amount must not be zero"),
        ("r,2026-03-01,1.00,usd,food,", "unknown currency 'usd'"),
        ("r,2026-03-01,1.00,GBP,food,", "unknown currency 'GBP'"),
        ("r,2026-03-01,1.00,ILS, ,", "empty category"),
        (",2026-03-01,1.00,ILS,food,", "empty id"),
        ("r,2026-03-01,1.00,ILS,food", "expected 6 fields, got 5"),
        ("r,2026-03-01,1.00,ILS,food,,", "expected 6 fields, got 7"),
    ],
)
def test_bad_row_reports_line_and_reason(row, reason):
    # header (1), good row (2), blank line (3), bad row (4), later bad row (5)
    err = _error(HEADER + GOOD + "\n" + row + "\n" + "z,bad-date,x,y,,\n")
    assert err.line == 4
    assert err.reason == reason
    assert str(err) == f"line 4: {reason}"


def test_bad_amount_fixture_names_line_3():
    with pytest.raises(LedgerError) as info:
        parse_csv(FIXTURES / "bad_amount.csv")
    assert (info.value.line, info.value.reason) == (
        3,
        "amount '-2.505' has more than 2 decimal places",
    )


def test_duplicate_id_names_second_line():
    err = _error(HEADER + "t1,2026-03-01,1.00,ILS,a,\n\nt1,2026-03-02,2.00,ILS,b,\n")
    assert err.line == 4
    assert err.reason == "duplicate id 't1' (first seen on line 2)"


def test_missing_columns_in_canonical_order():
    err = _error("memo,amount,id,date\n")
    assert (err.line, err.reason) == (1, "missing column(s): currency, category")


def test_missing_columns_message_from_story():
    err = _error("id,date,amount\n")
    assert (err.line, err.reason) == (1, "missing column(s): currency, category, memo")
    assert str(err) == "line 1: missing column(s): currency, category, memo"


def test_empty_file_is_missing_header():
    with pytest.raises(LedgerError) as info:
        parse_csv(FIXTURES / "empty.csv")
    assert (info.value.line, info.value.reason) == (1, "missing header")
    assert _error("").reason == "missing header"


def test_parse_lines_matches_parse_csv():
    for name in ("sample.csv", "bom_blank.csv"):
        path = FIXTURES / name
        with open(path, encoding="utf-8-sig", newline="") as f:
            assert parse_lines(f) == parse_csv(path)
        # text that still carries the BOM parses the same way
        raw = path.read_text(encoding="utf-8")
        assert parse_lines(io.StringIO(raw)) == parse_csv(path)
    assert parse_lines(HEADER.splitlines(keepends=True) + [GOOD]) == parse_text(HEADER + GOOD)


def test_csv_level_error_becomes_ledger_error():
    # a field beyond csv.field_size_limit() makes the csv module itself fail
    err = _error(HEADER + GOOD + "r,2026-03-01,1.00,ILS,food," + "m" * 200_000 + "\n")
    assert err.line == 3
    assert err.reason.startswith("malformed CSV: ")
