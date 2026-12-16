"""Tests for the ledger model and CSV parser (ELCODE-1 t1, scenarios 1-8)."""

from __future__ import annotations

import dataclasses
import io
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ledger"
HEADER = "id,date,amount,currency,category,memo\n"


def parse_text(text: str) -> list[Transaction]:
    return parse_lines(io.StringIO(text, newline=""))


def test_sample_parses_nine_rows_in_order():
    rows = parse_csv(FIXTURES / "sample.csv")
    assert [t.id for t in rows] == [f"t00{i}" for i in range(1, 10)]
    first, salary = rows[0], rows[1]
    assert first == Transaction(
        "t001", date(2026, 2, 27), Decimal("-99.99"), "ILS", "groceries", "supermarket"
    )
    assert isinstance(salary.amount, Decimal)
    assert str(salary.amount) == "12000.00"
    assert rows[2].memo == ""
    assert [t.date.month for t in rows].count(3) == 7
    assert rows[-1].date == date(2026, 4, 1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        salary.amount = Decimal("1")  # type: ignore[misc]


def test_header_order_is_free_and_fields_are_stripped():
    rows = parse_text(
        "memo , category,currency,amount,date,id,extra\n"
        " hello , food ,  USD , -3.5 , 2026-03-04 , a1 ,ignored\n"
    )
    assert rows == [
        Transaction("a1", date(2026, 3, 4), Decimal("-3.5"), "USD", "food", "hello")
    ]


def test_bom_blank_lines_and_quoted_memo():
    rows = parse_csv(FIXTURES / "bom_blank.csv")
    assert [t.id for t in rows] == ["b1", "b2"]
    assert rows[0].memo == ""
    assert rows[1].memo == "lunch, with team"


def test_header_only_is_empty():
    assert parse_text(HEADER) == []
    assert parse_text(HEADER.rstrip("\n")) == []


GOOD = "g1,2026-03-01,1.00,ILS,misc,m\n"


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ("r,2026-3-1,1.00,ILS,misc,m", "date '2026-3-1' is not YYYY-MM-DD"),
        ("r,2026-02-30,1.00,ILS,misc,m", "date '2026-02-30' is not a calendar date"),
        ("r,2026-03-01,abc,ILS,misc,m", "amount 'abc' is not a number"),
        ("r,2026-03-01,NaN,ILS,misc,m", "amount 'NaN' is not a number"),
        ("r,2026-03-01,Infinity,ILS,misc,m", "amount 'Infinity' is not a number"),
        ("r,2026-03-01,1e3,ILS,misc,m", "amount '1e3' is not a number"),
        ("r,2026-03-01,1.505,ILS,misc,m", "amount '1.505' has more than 2 decimal places"),
        ("r,2026-03-01,1.500,ILS,misc,m", "amount '1.500' has more than 2 decimal places"),
        ("r,2026-03-01,0,ILS,misc,m", "amount must not be zero"),
        ("r,2026-03-01,-0.00,ILS,misc,m", "amount must not be zero"),
        ("r,2026-03-01,1.00,usd,misc,m", "unknown currency 'usd'"),
        ("r,2026-03-01,1.00,ILS, ,m", "empty category"),
        (" ,2026-03-01,1.00,ILS,misc,m", "empty id"),
        ("r,2026-03-01,1.00,ILS,misc", "expected 6 fields, got 5"),
    ],
)
def test_bad_row_raises_with_line_and_reason(row, reason):
    text = HEADER + GOOD + "\n" + row + "\n" + "z9,bad,row\n"
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 4
    assert info.value.reason == reason
    assert str(info.value) == f"line 4: {reason}"


def test_duplicate_id_names_second_line_and_first():
    text = HEADER + "t1,2026-03-01,1.00,ILS,misc,\n\nt1,2026-03-02,2.00,ILS,misc,\n"
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 4
    assert info.value.reason == "duplicate id 't1' (first seen on line 2)"


def test_line_numbers_follow_multiline_quoted_memo():
    text = HEADER + 'a,2026-03-01,1.00,ILS,misc,"two\nlines"\nb,2026-03-01,x,ILS,misc,\n'
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 4


def test_missing_columns_in_canonical_order():
    with pytest.raises(LedgerError) as info:
        parse_text("memo,amount,id,date\n")
    assert info.value.line == 1
    assert info.value.reason == "missing column(s): currency, category"
    with pytest.raises(LedgerError) as info:
        parse_text("date,id,amount\n")
    assert info.value.reason == "missing column(s): currency, category, memo"


def test_empty_file_is_missing_header():
    with pytest.raises(LedgerError) as info:
        parse_csv(FIXTURES / "empty.csv")
    assert (info.value.line, info.value.reason) == (1, "missing header")
    assert str(info.value) == "line 1: missing header"


def test_parse_lines_matches_parse_csv():
    path = FIXTURES / "sample.csv"
    assert parse_lines(io.StringIO(path.read_text(encoding="utf-8"))) == parse_csv(path)
    assert parse_lines(path.read_text(encoding="utf-8").splitlines(keepends=True)) == (
        parse_csv(path)
    )


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        # field count is checked before anything else
        (",2026-3-1,abc,usd,", "expected 6 fields, got 5"),
        # id before date
        (",2026-3-1,abc,usd,,m", "empty id"),
        # date before amount
        ("r,2026-3-1,abc,usd,,m", "date '2026-3-1' is not YYYY-MM-DD"),
        # amount before currency
        ("r,2026-03-01,abc,usd,,m", "amount 'abc' is not a number"),
        # currency before category
        ("r,2026-03-01,1.00,usd,,m", "unknown currency 'usd'"),
        # category before duplicate id
        ("g1,2026-03-01,1.00,ILS,,m", "empty category"),
        # a duplicate id with a bad currency reports the currency
        ("g1,2026-03-01,1.00,usd,misc,m", "unknown currency 'usd'"),
    ],
)
def test_first_failing_check_wins(row, reason):
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + GOOD + row + "\n")
    assert (info.value.line, info.value.reason) == (3, reason)


def test_unterminated_quote_is_an_error_not_a_swallowed_file():
    text = (
        HEADER
        + 't1,2026-03-01,100.00,ILS,misc,"lunch\n'
        + "t2,2026-03-02,-50.00,ILS,misc,\n"
        + "t3,2026-03-03,-20.00,ILS,misc,\n"
    )
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 2
    assert info.value.reason == "unterminated quoted field"


def test_unterminated_quote_in_header_is_line_1():
    with pytest.raises(LedgerError) as info:
        parse_text('id,date,amount,currency,category,"memo\n' + GOOD)
    assert (info.value.line, info.value.reason) == (1, "unterminated quoted field")


def test_unterminated_quote_on_the_last_line_without_newline():
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + GOOD + '\nr,2026-03-01,1.00,ILS,misc,"no end')
    assert (info.value.line, info.value.reason) == (4, "unterminated quoted field")


@pytest.mark.parametrize(
    "row",
    [
        'r,2026-03-01,1.00,ILS,misc,"lunch, team" ',  # trailing space
        'r,2026-03-01,1.00,ILS,misc,"lunch, team"\t',  # trailing tab
        'r,2026-03-01,1.00,ILS,"misc" ,"lunch, team"',  # space before a comma
    ],
)
def test_whitespace_around_quoted_fields_is_tolerated(row):
    *_, last = parse_text(HEADER + GOOD + row + "\n")
    assert last.category == "misc"
    assert last.memo == "lunch, team"


def test_escaped_quotes_and_multiline_memo_are_not_unterminated():
    rows = parse_text(
        HEADER + 'a,2026-03-01,1.00,ILS,misc,"say ""hi"",\nthen go"\n' + GOOD
    )
    assert rows[0].memo == 'say "hi",\nthen go'
    assert [t.id for t in rows] == ["a", "g1"]


def test_oversized_field_is_a_ledger_error():
    huge = "x" * 200_000
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + GOOD + f'r,2026-03-01,1.00,ILS,misc,"{huge}"\n')
    assert info.value.line == 3
    assert info.value.reason.startswith("malformed CSV: field larger than field limit")
