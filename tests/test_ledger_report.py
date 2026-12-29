import datetime
import itertools
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import RATES, CategoryTotal, LedgerError, Transaction, monthly_report, parse_csv

_IDS = itertools.count(1)
SAMPLE = Path(__file__).resolve().parent / "fixtures" / "ledger" / "sample.csv"


@pytest.fixture(scope="module")
def sample():
    return parse_csv(SAMPLE)


def tx(amount, currency="ILS", category="c", day=1):
    return Transaction(f"x{next(_IDS)}", datetime.date(2026, 3, day), Decimal(amount), currency, category, "")


def test_march_in_ils(sample):
    r = monthly_report(sample, "2026-03")
    assert (r.month, r.base, r.count) == ("2026-03", "ILS", 7)
    assert (r.income, r.expense, r.net) == (Decimal("12925.00"), Decimal("-3025.50"), Decimal("9899.50"))
    assert r.categories == [
        CategoryTotal("salary", Decimal("12000.00"), 1),
        CategoryTotal("rent", Decimal("-1500.00"), 1),
        CategoryTotal("freelance", Decimal("925.00"), 1),
        CategoryTotal("groceries", Decimal("-760.50"), 2),
        CategoryTotal("software", Decimal("-444.00"), 1),
        CategoryTotal("travel", Decimal("-321.00"), 1),
    ]


def test_rates_constant():
    assert RATES == {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}


def test_march_in_usd(sample):
    r = monthly_report(sample, "2026-03", base="USD")
    assert r.base == "USD"
    totals = {c.name: c.total for c in r.categories}
    assert totals["salary"] == Decimal("3243.24")
    assert totals["freelance"] == Decimal("250.00")
    assert (r.income, r.expense, r.net) == (Decimal("3493.24"), Decimal("-817.70"), Decimal("2675.54"))


def test_rounding_once_after_summing_half_even():
    assert monthly_report([tx("0.05")], "2026-03", base="EUR").income == Decimal("0.01")
    three = [tx("0.05"), tx("0.05"), tx("0.05")]
    r = monthly_report(three, "2026-03", base="EUR")
    assert r.income == Decimal("0.04")
    assert r.categories[0].total == Decimal("0.04")


def test_negative_zero_is_printed_as_zero():
    r = monthly_report([tx("-0.01")], "2026-03", base="EUR")
    assert str(r.expense) == "0.00" and str(r.net) == "0.00"


def test_two_places_always():
    r = monthly_report([tx("5"), tx("-2")], "2026-03")
    assert (str(r.income), str(r.expense), str(r.net)) == ("5.00", "-2.00", "3.00")


def test_top(sample):
    r = monthly_report(sample, "2026-03", top=2)
    assert [c.name for c in r.categories] == ["salary", "rent"]
    assert (r.count, r.income, r.expense, r.net) == (7, Decimal("12925.00"), Decimal("-3025.50"), Decimal("9899.50"))
    assert len(monthly_report(sample, "2026-03", top=99).categories) == 6
    assert len(monthly_report(sample, "2026-03", top=None).categories) == 6


def test_ties_ordered_by_name():
    r = monthly_report([tx("-10", category="b"), tx("10", category="a"), tx("-20", category="z")], "2026-03")
    assert [c.name for c in r.categories] == ["z", "a", "b"]


def test_empty_month(sample):
    r = monthly_report(sample, "2026-05")
    assert r.count == 0 and r.categories == []
    assert r.income == r.expense == r.net == Decimal("0.00")
    assert r.to_dict() == {
        "month": "2026-05", "base": "ILS", "count": 0,
        "income": "0.00", "expense": "0.00", "net": "0.00", "categories": [],
    }


def test_only_the_month_counts(sample):
    assert monthly_report(sample, "2026-02").categories == [CategoryTotal("groceries", Decimal("-99.99"), 1)]


def test_rates_parameter():
    rates = {"ILS": Decimal(1), "USD": Decimal(2), "EUR": Decimal(4)}
    assert monthly_report([tx("10", currency="USD")], "2026-03", rates=rates).income == Decimal("20.00")


@pytest.mark.parametrize("month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", "", "2026-031"])
def test_bad_month(sample, month):
    with pytest.raises(ValueError) as info:
        monthly_report(sample, month)
    assert not isinstance(info.value, LedgerError)


def test_bad_base_and_top(sample):
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", base="GBP")
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", top=0)


def test_currency_missing_from_custom_rates():
    with pytest.raises(ValueError, match="no rate for currency 'EUR'"):
        monthly_report([tx("1", currency="EUR")], "2026-03", rates={"ILS": Decimal(1)})
