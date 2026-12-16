"""ERECHK-1 t1: the ledger model and CSV parser (R1, R2)."""

import csv
import dataclasses
import datetime
import io
import pathlib
from decimal import Decimal

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures" / "ledger"
HEADER = "id,date,amount,currency,category,memo"


def parse_text(text):
    return parse_lines(io.StringIO(text))


def error_for(text):
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    return info.value


class TestSample:
    def test_nine_transactions_in_file_order(self):
        txs = parse_csv(FIXTURES / "sample.csv")
        assert [t.id for t in txs] == [f"t00{i}" for i in range(1, 10)]
        assert all(isinstance(t, Transaction) for t in txs)

    def test_field_types_and_exact_amount(self):
        salary = parse_csv(FIXTURES / "sample.csv")[1]
        assert salary == Transaction(
            id="t002",
            date=datetime.date(2026, 3, 1),
            amount=Decimal("12000.00"),
            currency="ILS",
            category="salary",
            memo="March salary",
        )
        assert str(salary.amount) == "12000.00"

    def test_transaction_is_frozen(self):
        tx = parse_csv(FIXTURES / "sample.csv")[0]
        with pytest.raises(dataclasses.FrozenInstanceError):
            tx.amount = Decimal("1")

    def test_month_spread(self):
        months = [t.date.strftime("%Y-%m") for t in parse_csv(FIXTURES / "sample.csv")]
        assert months.count("2026-03") == 7
        assert months.count("2026-02") == 1
        assert months.count("2026-04") == 1


class TestHeaderOrderAndStripping:
    def test_columns_matched_by_name_and_fields_stripped(self):
        text = (
            "memo,category,currency,amount,date,id\n"
            "  a memo  , food ,  USD , -3.10 , 2026-03-04 ,  x1 \n"
        )
        assert parse_text(text) == [
            Transaction(
                "x1", datetime.date(2026, 3, 4), Decimal("-3.10"), "USD", "food", "a memo"
            )
        ]

    def test_extra_columns_are_ignored(self):
        text = "id,extra,date,amount,currency,category,memo,note\nx1,?,2026-03-04,5,ILS,gift,,n\n"
        [tx] = parse_text(text)
        assert (tx.id, tx.amount, tx.category, tx.memo) == ("x1", Decimal("5"), "gift", "")

    def test_header_names_are_stripped(self):
        text = " id , date ,amount,currency,category, memo \nx1,2026-03-04,5,ILS,gift,m\n"
        assert parse_text(text)[0].memo == "m"


class TestBomAndBlankLines:
    def test_bom_blank_lines_empty_and_quoted_memo(self):
        txs = parse_csv(FIXTURES / "bom_blank.csv")
        assert [t.id for t in txs] == ["b1", "b2"]
        assert txs[0].memo == ""
        assert txs[1].memo == "coffee, beans"

    def test_bom_in_string_input_is_ignored(self):
        text = "\ufeff" + HEADER + "\nx1,2026-03-04,5,ILS,gift,m\n"
        assert parse_text(text)[0].id == "x1"

    def test_blank_lines_count_towards_line_numbers(self):
        text = HEADER + "\n\n  \nx1,2026-03-04,abc,ILS,gift,m\n"
        assert error_for(text).line == 4

    def test_line_of_record_after_multiline_quoted_memo(self):
        text = HEADER + '\nx1,2026-03-04,5,ILS,gift,"two\nlines"\nx2,2026-03-04,0,ILS,gift,m\n'
        assert error_for(text).line == 4


class TestHeaderOnly:
    def test_header_only_returns_empty_list(self):
        assert parse_text(HEADER + "\n") == []

    def test_header_only_without_newline(self):
        assert parse_text(HEADER) == []


BAD_ROWS = [
    ("x1,2026-3-1,5,ILS,food,m", "date '2026-3-1' is not YYYY-MM-DD"),
    ("x1,2026-02-30,5,ILS,food,m", "date '2026-02-30' is not a calendar date"),
    ("x1,2026-03-01,abc,ILS,food,m", "amount 'abc' is not a number"),
    ("x1,2026-03-01,NaN,ILS,food,m", "amount 'NaN' is not a number"),
    ("x1,2026-03-01,Infinity,ILS,food,m", "amount 'Infinity' is not a number"),
    ("x1,2026-03-01,-inf,ILS,food,m", "amount '-inf' is not a number"),
    ("x1,2026-03-01,1e3,ILS,food,m", "amount '1e3' is not a number"),
    ("x1,2026-03-01,,ILS,food,m", "amount '' is not a number"),
    ("x1,2026-03-01,1.505,ILS,food,m", "amount '1.505' has more than 2 decimal places"),
    ("x1,2026-03-01,0,ILS,food,m", "amount must not be zero"),
    ("x1,2026-03-01,-0.00,ILS,food,m", "amount must not be zero"),
    ("x1,2026-03-01,5,usd,food,m", "unknown currency 'usd'"),
    ("x1,2026-03-01,5,GBP,food,m", "unknown currency 'GBP'"),
    ("x1,2026-03-01,5,ILS,  ,m", "empty category"),
    (" ,2026-03-01,5,ILS,food,m", "empty id"),
    ("x1,2026-03-01,5,ILS,food", "expected 6 fields, got 5"),
    ("x1,2026-03-01,5,ILS,food,m,extra", "expected 6 fields, got 7"),
]


class TestBadRow:
    @pytest.mark.parametrize("row,reason", BAD_ROWS)
    def test_reason_line_and_message(self, row, reason):
        error = error_for(HEADER + "\nok,2026-03-01,1.00,EUR,food,m\n" + row + "\n")
        assert error.line == 3
        assert error.reason == reason
        assert str(error) == f"line 3: {reason}"

    def test_parsing_stops_at_first_bad_row(self):
        text = HEADER + "\nx1,2026-03-01,0,ILS,food,m\nx2,2026-3-1,5,ILS,food,m\n"
        error = error_for(text)
        assert (error.line, error.reason) == (2, "amount must not be zero")

    def test_ledger_error_is_an_exception_with_args(self):
        error = LedgerError(7, "empty id")
        assert isinstance(error, Exception)
        assert (error.line, error.reason, error.args) == (7, "empty id", (7, "empty id"))

    def test_malformed_csv_is_a_ledger_error(self):
        # A field longer than csv's field size limit makes the reader raise csv.Error.
        long_memo = "x" * (csv.field_size_limit() + 1)
        text = HEADER + "\nx1,2026-03-01,5,ILS,food,m\nx2,2026-03-01,5,ILS,food," + long_memo + "\n"
        error = error_for(text)
        assert error.line == 3
        assert error.reason.startswith("malformed CSV: ")


class TestDuplicateId:
    def test_second_occurrence_is_reported(self):
        text = HEADER + "\nt1,2026-03-01,5,ILS,food,m\n\nt1,2026-03-02,6,ILS,food,m\n"
        error = error_for(text)
        assert error.line == 4
        assert error.reason == "duplicate id 't1' (first seen on line 2)"


class TestHeaderProblems:
    def test_missing_columns_in_canonical_order(self):
        error = error_for("memo,amount,id,date\nx,5,x1,2026-03-01\n")
        assert error.line == 1
        assert error.reason == "missing column(s): currency, category"

    def test_story_missing_columns_message(self):
        error = error_for("id,date,amount\n")
        assert (error.line, error.reason) == (1, "missing column(s): currency, category, memo")
        assert str(error) == "line 1: missing column(s): currency, category, memo"

    def test_empty_file(self):
        with pytest.raises(LedgerError) as info:
            parse_csv(FIXTURES / "empty.csv")
        assert (info.value.line, info.value.reason) == (1, "missing header")

    def test_blank_first_line_is_missing_header(self):
        error = error_for("\n" + HEADER + "\n")
        assert (error.line, error.reason) == (1, "missing header")


class TestEntryPoints:
    @pytest.mark.parametrize("name", ["sample.csv", "bom_blank.csv"])
    def test_parse_lines_matches_parse_csv(self, name):
        path = FIXTURES / name
        text = path.read_text(encoding="utf-8-sig")
        assert parse_lines(io.StringIO(text, newline="")) == parse_csv(path)

    def test_parse_lines_accepts_a_list_of_lines(self):
        lines = [HEADER + "\n", "x1,2026-03-04,5,ILS,gift,m\n"]
        assert parse_lines(lines)[0].id == "x1"

    def test_parse_csv_accepts_str_path(self):
        assert len(parse_csv(str(FIXTURES / "sample.csv"))) == 9
