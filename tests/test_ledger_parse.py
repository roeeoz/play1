"""ELCODE-1 t1: ledger model and CSV parsing (Scenarios 1-8)."""

import dataclasses
import datetime
import io
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = REPO_ROOT / "tests" / "fixtures" / "ledger"
HEADER = "id,date,amount,currency,category,memo\n"


def parse_text(text):
    return parse_lines(io.StringIO(text))


def parse_error(text):
    with pytest.raises(LedgerError) as excinfo:
        parse_text(text)
    return excinfo.value


# Scenario 1
def test_sample_parses_nine_transactions_in_file_order():
    transactions = parse_csv(FIXTURES / "sample.csv")
    assert [t.id for t in transactions] == [f"t00{i}" for i in range(1, 10)]
    months = [f"{t.date:%Y-%m}" for t in transactions]
    assert months.count("2026-03") == 7
    assert months[0] == "2026-02" and months[-1] == "2026-04"


def test_sample_field_types_and_values():
    transactions = parse_csv(FIXTURES / "sample.csv")
    salary = transactions[1]
    assert salary == Transaction(
        id="t002",
        date=datetime.date(2026, 3, 1),
        amount=Decimal("12000.00"),
        currency="ILS",
        category="salary",
        memo="March salary",
    )
    assert str(salary.amount) == "12000.00"
    assert transactions[2].memo == ""
    assert transactions[5].memo == "IDE, yearly"
    for t in transactions:
        assert isinstance(t.id, str)
        assert isinstance(t.date, datetime.date)
        assert isinstance(t.amount, Decimal)
        assert isinstance(t.currency, str)
        assert isinstance(t.category, str)
        assert isinstance(t.memo, str)


def test_transaction_is_frozen():
    t = parse_csv(FIXTURES / "sample.csv")[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        t.amount = Decimal("1")


# Scenario 2
def test_columns_matched_by_name_fields_stripped_extra_ignored():
    text = (
        "memo, category ,currency,amount,date,id,extra\n"
        "  lunch  ,  food , USD ,  -7.25 , 2026-03-04 ,  x1  , whatever\n"
    )
    assert parse_text(text) == [
        Transaction("x1", datetime.date(2026, 3, 4), Decimal("-7.25"), "USD", "food", "lunch")
    ]


def test_padded_row_with_quoted_fields():
    text = HEADER + 't010, 2026-03-03, -45.00, ILS, "groceries", "pizza, beer"\n'
    assert parse_text(text) == [
        Transaction(
            "t010", datetime.date(2026, 3, 3), Decimal("-45.00"), "ILS", "groceries", "pizza, beer"
        )
    ]


def test_unterminated_quote_after_padding_is_an_error_not_swallowed_rows():
    text = HEADER + 't1, 2026-03-01, 1, ILS, food, "pizza\nt2, 2026-03-02, 5, ILS, food, x\n'
    err = parse_error(text)
    assert err.line == 2
    assert err.reason.startswith("malformed CSV: ")


def test_unterminated_quote_without_padding_is_an_error():
    err = parse_error(HEADER + 't0,2026-03-01,1,ILS,food,ok\n\nt1,2026-03-01,1,ILS,food,"pizza\n')
    assert err.line == 4
    assert err.reason.startswith("malformed CSV: ")


@pytest.mark.parametrize("row", ['t1,2026-03-01,1,ILS,food,"pizza" ', 't1,2026-03-01,1,ILS,"food" ,m', 't1,2026-03-01,1,ILS,food,"a"b'])
def test_text_after_closing_quote_is_an_error(row):
    err = parse_error(HEADER + row + "\n")
    assert err.line == 2
    assert err.reason.startswith("malformed CSV: ")


def test_unterminated_quote_in_header_is_line_1():
    err = parse_error('id,date,amount,currency,category,"memo\n')
    assert err.line == 1
    assert err.reason.startswith("malformed CSV: ")


# Scenario 3
def test_bom_blank_lines_and_quoted_memo():
    transactions = parse_csv(FIXTURES / "bom_blank.csv")
    assert [t.id for t in transactions] == ["b1", "b2"]
    assert transactions[0].memo == ""
    assert transactions[1].memo == "rent, March"


# Scenario 4
def test_header_only_gives_empty_list():
    assert parse_text(HEADER) == []
    assert parse_text(HEADER.rstrip("\n")) == []


# Scenario 5
@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ("t1,2026-3-1,1,ILS,c,", "date '2026-3-1' is not YYYY-MM-DD"),
        ("t1,2026/03/01,1,ILS,c,", "date '2026/03/01' is not YYYY-MM-DD"),
        ("t1,2026-02-30,1,ILS,c,", "date '2026-02-30' is not a calendar date"),
        ("t1,2026-13-01,1,ILS,c,", "date '2026-13-01' is not a calendar date"),
        ("t1,2026-03-01,abc,ILS,c,", "amount 'abc' is not a number"),
        ("t1,2026-03-01,NaN,ILS,c,", "amount 'NaN' is not a number"),
        ("t1,2026-03-01,Infinity,ILS,c,", "amount 'Infinity' is not a number"),
        ("t1,2026-03-01,-Infinity,ILS,c,", "amount '-Infinity' is not a number"),
        ("t1,2026-03-01,1e3,ILS,c,", "amount '1e3' is not a number"),
        ("t1,2026-03-01,,ILS,c,", "amount '' is not a number"),
        ("t1,2026-03-01,1.505,ILS,c,", "amount '1.505' has more than 2 decimal places"),
        ("t1,2026-03-01,0,ILS,c,", "amount must not be zero"),
        ("t1,2026-03-01,-0.00,ILS,c,", "amount must not be zero"),
        ("t1,2026-03-01,1,usd,c,", "unknown currency 'usd'"),
        ("t1,2026-03-01,1,GBP,c,", "unknown currency 'GBP'"),
        ("t1,2026-03-01,1,ILS, ,", "empty category"),
        (" ,2026-03-01,1,ILS,c,", "empty id"),
        ("t1,2026-03-01,1,ILS,c", "expected 6 fields, got 5"),
        ("t1,2026-03-01,1,ILS,c,m,x", "expected 6 fields, got 7"),
    ],
)
def test_bad_row_raises_ledger_error_with_line_and_reason(row, reason):
    err = parse_error(HEADER + "ok,2026-03-01,1.00,ILS,c,m\n" + row + "\n")
    assert err.line == 3
    assert err.reason == reason
    assert str(err) == f"line 3: {reason}"


def test_valid_amount_forms():
    rows = ["a,2026-03-01,+5,ILS,c,", "b,2026-03-01,-0.5,ILS,c,", "c,2026-03-01,1.50,EUR,c,"]
    amounts = [t.amount for t in parse_text(HEADER + "\n".join(rows))]
    assert [str(a) for a in amounts] == ["5", "-0.5", "1.50"]


def test_line_numbers_count_blank_lines():
    err = parse_error(HEADER + "\n   \nt1,2026-03-01,abc,ILS,c,\n")
    assert err.line == 4


def test_bad_row_after_multiline_memo_reports_its_own_start_line():
    text = HEADER + 't1,2026-03-01,1,ILS,food,"first\nsecond"\n\nt2,2026-03-02,abc,ILS,food,"a\nb"\n'
    err = parse_error(text)
    assert (err.line, err.reason) == (5, "amount 'abc' is not a number")


def test_multiline_memo_row_is_reported_at_its_first_line():
    err = parse_error(HEADER + 't1,2026-03-01,abc,ILS,food,"first\nsecond"\n')
    assert err.line == 2


def test_duplicate_id_line_numbers_with_multiline_memo():
    text = HEADER + 't1,2026-03-01,1,ILS,c,"a\nb"\nt1,2026-03-02,2,ILS,c,\n'
    err = parse_error(text)
    assert err.line == 4
    assert err.reason == "duplicate id 't1' (first seen on line 2)"


def test_parsing_stops_at_first_bad_row():
    err = parse_error(HEADER + "t1,2026-03-01,0,ILS,c,\nt2,2026-03-01,1,usd,c,\n")
    assert (err.line, err.reason) == (2, "amount must not be zero")


# Scenario 6
def test_duplicate_id_names_second_line():
    err = parse_error(HEADER + "t1,2026-03-01,1,ILS,c,\n\nt1,2026-03-02,2,ILS,c,\n")
    assert err.line == 4
    assert err.reason == "duplicate id 't1' (first seen on line 2)"


# Scenario 7
def test_missing_columns_listed_in_canonical_order():
    err = parse_error("amount,id,date\nt1,2026-03-01,1\n")
    assert (err.line, err.reason) == (1, "missing column(s): currency, category, memo")
    assert str(err) == "line 1: missing column(s): currency, category, memo"


def test_missing_columns_order_is_canonical_not_header_order():
    err = parse_error("memo,category,amount\n")
    assert err.reason == "missing column(s): id, date, currency"


def test_empty_file_is_missing_header():
    with pytest.raises(LedgerError) as excinfo:
        parse_csv(FIXTURES / "empty.csv")
    assert (excinfo.value.line, excinfo.value.reason) == (1, "missing header")


def test_blank_first_line_is_missing_header():
    err = parse_error("\n" + HEADER)
    assert (err.line, err.reason) == (1, "missing header")


# Scenario 8
def test_parse_lines_matches_parse_csv():
    path = FIXTURES / "sample.csv"
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    assert parse_lines(io.StringIO(text)) == parse_csv(path)
    assert parse_lines(text.splitlines(keepends=True)) == parse_csv(path)


def test_parse_csv_reports_bad_row_line_from_file():
    with pytest.raises(LedgerError) as excinfo:
        parse_csv(FIXTURES / "bad_amount.csv")
    assert excinfo.value.line == 3
    assert excinfo.value.reason == "amount '-2.505' has more than 2 decimal places"
