import datetime
import io
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import LedgerError, Transaction, parse_csv, parse_lines

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ledger"
HEADER = "id,date,amount,currency,category,memo\n"


def parse_text(text):
    return parse_lines(io.StringIO(text, newline=""))


def test_sample_parses_nine_rows_in_order():
    txs = parse_csv(FIXTURES / "sample.csv")
    assert [t.id for t in txs] == [f"t00{i}" for i in range(1, 10)]
    assert all(isinstance(t, Transaction) for t in txs)
    first, salary = txs[0], txs[1]
    assert first.date == datetime.date(2026, 2, 27)
    assert txs[-1].date == datetime.date(2026, 4, 1)
    assert sum(t.date.strftime("%Y-%m") == "2026-03" for t in txs) == 7
    assert salary == Transaction("t002", datetime.date(2026, 3, 1), Decimal("12000.00"), "ILS", "salary", "March salary")
    assert str(salary.amount) == "12000.00"
    assert txs[6].memo == ""
    with pytest.raises(AttributeError):
        salary.amount = Decimal("1")  # frozen


def test_header_order_is_free_and_fields_are_stripped():
    text = "memo,category,currency,amount,date,id,extra\n  lunch , food , USD , -3.50 , 2026-03-04 ,  a1 ,ignored\n"
    (t,) = parse_text(text)
    assert t == Transaction("a1", datetime.date(2026, 3, 4), Decimal("-3.50"), "USD", "food", "lunch")


def test_bom_blank_lines_and_quoted_memo():
    first, second = parse_csv(FIXTURES / "bom_blank.csv")
    assert first.id == "b1" and first.memo == ""
    assert second.id == "b2" and second.memo == "rent, parking"


def test_header_only_is_empty():
    assert parse_text(HEADER) == []


def test_bom_in_string_input_is_ignored():
    assert parse_text("\ufeff" + HEADER + "a,2026-03-01,1,ILS,x,\n")[0].id == "a"


@pytest.mark.parametrize(
    "row, reason",
    [
        ("a,2026-3-1,1.00,ILS,x,m", "date '2026-3-1' is not YYYY-MM-DD"),
        ("a,2026-02-30,1.00,ILS,x,m", "date '2026-02-30' is not a calendar date"),
        ("a,2026-03-01,abc,ILS,x,m", "amount 'abc' is not a number"),
        ("a,2026-03-01,NaN,ILS,x,m", "amount 'NaN' is not a number"),
        ("a,2026-03-01,Infinity,ILS,x,m", "amount 'Infinity' is not a number"),
        ("a,2026-03-01,1e3,ILS,x,m", "amount '1e3' is not a number"),
        ("a,2026-03-01,1.505,ILS,x,m", "amount '1.505' has more than 2 decimal places"),
        ("a,2026-03-01,0.00,ILS,x,m", "amount must not be zero"),
        ("a,2026-03-01,1.00,usd,x,m", "unknown currency 'usd'"),
        ("a,2026-03-01,1.00,ILS, ,m", "empty category"),
        (",2026-03-01,1.00,ILS,x,m", "empty id"),
        ("a,2026-03-01,1.00,ILS,x", "expected 6 fields, got 5"),
    ],
)
def test_bad_row_raises_with_line_and_reason(row, reason):
    text = HEADER + "ok,2026-03-01,1.00,ILS,x,m\n\n" + row + "\nnever,bad,row\n"
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 4
    assert info.value.reason == reason
    assert str(info.value) == f"line 4: {reason}"


def test_duplicate_id_names_both_lines():
    text = HEADER + "t1,2026-03-01,1.00,ILS,x,\n\nt1,2026-03-02,2.00,ILS,y,\n"
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert (info.value.line, info.value.reason) == (4, "duplicate id 't1' (first seen on line 2)")


def test_missing_columns_in_canonical_order():
    with pytest.raises(LedgerError) as info:
        parse_text("amount,id,date\n")
    assert (info.value.line, info.value.reason) == (1, "missing column(s): currency, category, memo")


def test_header_error_names_its_physical_line():
    with pytest.raises(LedgerError) as info:
        parse_text("\n  \nid,date,amount,currency,category\n")
    assert (info.value.line, info.value.reason) == (3, "missing column(s): memo")


@pytest.mark.parametrize(
    "row, reason",
    [
        (",,,,,", "empty id"),
        (",,", "expected 6 fields, got 3"),
    ],
)
def test_row_of_empty_fields_is_not_blank(row, reason):
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + row + "\n")
    assert (info.value.line, info.value.reason) == (2, reason)


def test_unclosed_quote_is_a_bad_row_not_swallowed_rows():
    text = (
        HEADER
        + "a1,2026-03-01,1.00,ILS,x,ok\n"
        + 'a2,2026-03-02,2.00,ILS,x,"never closed\n'
        + "a3,2026-03-03,3.00,ILS,x,lost\n"
    )
    with pytest.raises(LedgerError) as info:
        parse_text(text)
    assert info.value.line == 3
    assert info.value.reason.startswith("malformed CSV: ")


def test_quoted_field_followed_by_trailing_spaces_is_accepted():
    text = HEADER + 'b2,2026-03-02,-20.00,ILS,car,"rent, parking"  \t\r\nb3,2026-03-03,-1.00,ILS,car,x\n'
    first, second = parse_text(text)
    assert first.memo == "rent, parking"
    assert second.id == "b3"


def test_quoted_field_padded_before_a_comma_is_a_bad_row():
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + 'a1,2026-03-01,1.00,ILS,"x" ,memo\n')
    assert info.value.line == 2
    assert info.value.reason.startswith("malformed CSV: ")


def test_stray_character_after_closing_quote_is_a_bad_row():
    with pytest.raises(LedgerError) as info:
        parse_text(HEADER + 'a1,2026-03-01,1.00,ILS,x,"memo"x\n')
    assert info.value.line == 2
    assert info.value.reason.startswith("malformed CSV: ")


def test_empty_file_is_missing_header():
    with pytest.raises(LedgerError) as info:
        parse_csv(FIXTURES / "empty.csv")
    assert (info.value.line, info.value.reason) == (1, "missing header")


def test_parse_lines_matches_parse_csv():
    path = FIXTURES / "sample.csv"
    text = path.read_text(encoding="utf-8")
    assert parse_lines(io.StringIO(text, newline="")) == parse_csv(path)
    assert parse_lines(text.splitlines(keepends=True)) == parse_csv(path)
