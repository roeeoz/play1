import dataclasses
import datetime
import io
import pathlib
from decimal import Decimal

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

FIXTURES = pathlib.Path(__file__).parent / "fixtures" / "ledger"

HEADER = "id,date,amount,currency,category,memo\n"


def parse_text(text):
    return parse_lines(io.StringIO(text))


def test_sample_parses_nine_transactions_in_file_order():
    transactions = parse_csv(FIXTURES / "sample.csv")

    assert [t.id for t in transactions] == [f"t00{i}" for i in range(1, 10)]
    first = transactions[1]
    assert first == Transaction(
        id="t002",
        date=datetime.date(2026, 3, 1),
        amount=Decimal("12000.00"),
        currency="ILS",
        category="salary",
        memo="March salary",
    )
    assert str(first.amount) == "12000.00"
    for t in transactions:
        assert isinstance(t.id, str)
        assert isinstance(t.date, datetime.date)
        assert isinstance(t.amount, Decimal)
        assert isinstance(t.currency, str)
        assert isinstance(t.category, str)
        assert isinstance(t.memo, str)
    assert sum(t.date.month == 3 for t in transactions) == 7


def test_transaction_is_frozen():
    t = parse_csv(FIXTURES / "sample.csv")[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        t.amount = Decimal("1")


def test_columns_matched_by_name_fields_stripped_extra_columns_ignored():
    text = (
        "memo, category ,currency,amount,date,id,note\n"
        " coffee , food , EUR , -3.50 , 2026-03-09 , c1 , ignored \n"
    )

    assert parse_text(text) == [
        Transaction(
            id="c1",
            date=datetime.date(2026, 3, 9),
            amount=Decimal("-3.50"),
            currency="EUR",
            category="food",
            memo="coffee",
        )
    ]


def test_bom_blank_lines_empty_and_quoted_memo():
    transactions = parse_csv(FIXTURES / "bom_blank.csv")

    assert [t.id for t in transactions] == ["b1", "b2"]
    assert transactions[0].memo == ""
    assert transactions[1].memo == "lunch, with team"


def test_header_only_is_empty(tmp_path):
    path = tmp_path / "header.csv"
    path.write_text(HEADER, encoding="utf-8")

    assert parse_text(HEADER) == []
    assert parse_csv(path) == []


@pytest.mark.parametrize(
    "row, reason",
    [
        ("x,2026-3-1,1.00,ILS,c,m", "date '2026-3-1' is not YYYY-MM-DD"),
        ("x,2026-02-30,1.00,ILS,c,m", "date '2026-02-30' is not a calendar date"),
        ("x,2026-03-01,abc,ILS,c,m", "amount 'abc' is not a number"),
        ("x,2026-03-01,NaN,ILS,c,m", "amount 'NaN' is not a number"),
        ("x,2026-03-01,Infinity,ILS,c,m", "amount 'Infinity' is not a number"),
        ("x,2026-03-01,,ILS,c,m", "amount '' is not a number"),
        ("x,2026-03-01,1e3,ILS,c,m", "amount '1e3' is not a number"),
        ("x,2026-03-01,1.505,ILS,c,m", "amount '1.505' has more than 2 decimal places"),
        ("x,2026-03-01,0.00,ILS,c,m", "amount must not be zero"),
        ("x,2026-03-01,-0,ILS,c,m", "amount must not be zero"),
        ("x,2026-03-01,1.00,usd,c,m", "unknown currency 'usd'"),
        ("x,2026-03-01,1.00,ILS, ,m", "empty category"),
        (" ,2026-03-01,1.00,ILS,c,m", "empty id"),
        ("x,2026-03-01,1.00,ILS,c", "expected 6 fields, got 5"),
    ],
)
def test_bad_row_raises_ledger_error_with_line_and_reason(row, reason):
    text = HEADER + "ok,2026-03-01,1.00,ILS,c,m\n\n" + row + "\nlater,bad\n"

    with pytest.raises(LedgerError) as info:
        parse_text(text)

    assert info.value.line == 4
    assert info.value.reason == reason
    assert str(info.value) == f"line 4: {reason}"


def test_parsing_stops_at_first_bad_row():
    text = HEADER + "a,2026-03-01,abc,ILS,c,m\nb,2026-03-01,1.00,XXX,c,m\n"

    with pytest.raises(LedgerError) as info:
        parse_text(text)

    assert (info.value.line, info.value.reason) == (2, "amount 'abc' is not a number")


def test_duplicate_id_names_second_line_and_first():
    text = HEADER + "t1,2026-03-01,1.00,ILS,c,m\n\nt1,2026-03-02,2.00,ILS,c,m\n"

    with pytest.raises(LedgerError) as info:
        parse_text(text)

    assert info.value.line == 4
    assert info.value.reason == "duplicate id 't1' (first seen on line 2)"


def test_missing_columns_listed_in_canonical_order():
    with pytest.raises(LedgerError) as info:
        parse_text("amount,id,date\n")

    assert (info.value.line, info.value.reason) == (
        1,
        "missing column(s): currency, category, memo",
    )


def test_empty_file_is_missing_header():
    assert (FIXTURES / "empty.csv").stat().st_size == 0

    with pytest.raises(LedgerError) as info:
        parse_csv(FIXTURES / "empty.csv")

    assert (info.value.line, info.value.reason) == (1, "missing header")
    assert str(info.value) == "line 1: missing header"


def test_parse_lines_matches_parse_csv():
    path = FIXTURES / "sample.csv"
    text = path.read_text(encoding="utf-8")

    assert parse_lines(io.StringIO(text)) == parse_csv(path)
    assert parse_lines(text.splitlines(keepends=True)) == parse_csv(path)


@pytest.mark.parametrize(
    "rows, line, reason",
    [
        (
            'a,2026-03-01,1.00,ILS,c,"open memo\n\nb,2026-03-02,2.00,ILS,c,m\n',
            2,
            "malformed CSV: unexpected end of data",
        ),
        (
            'a,2026-03-01,1.00,ILS,c,m\nb,2026-03-02,2.00,ILS,c,"x"y\n',
            3,
            "malformed CSV: ',' expected after '\"'",
        ),
        (
            'a,2026-03-01,1.00,ILS,c,m\nb,2026-03-02,2.00,ILS,c,"m" \n',
            3,
            "malformed CSV: ',' expected after '\"'",
        ),
        (
            'a,2026-03-01,1.00,ILS,"c" ,m\n',
            2,
            "malformed CSV: ',' expected after '\"'",
        ),
    ],
)
def test_malformed_quoting_raises_at_the_rows_line(rows, line, reason):
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + rows)

    assert (info.value.line, info.value.reason) == (line, reason)


def test_space_before_opening_quote_is_part_of_an_unquoted_field():
    # Only text after a closing quote is malformed; a leading space makes the
    # field unquoted, so its quotes are kept, as the csv module always does.
    row = 'a,2026-03-01,1.00,ILS,c, "m"\n'

    assert parse_text(HEADER + row)[0].memo == '"m"'


def test_malformed_header_raises_at_line_1():
    with pytest.raises(LedgerError) as info:
        parse_text('"id,date,amount,currency,category,memo\n')

    assert (info.value.line, info.value.reason) == (
        1,
        "malformed CSV: unexpected end of data",
    )
