"""ELCODE-1 t2: monthly report (scenarios 9-18)."""

import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import RATES, CategoryTotal, LedgerError, Transaction, monthly_report, parse_csv

SAMPLE = Path(__file__).resolve().parent / "fixtures" / "ledger" / "sample.csv"
D = Decimal


@pytest.fixture(scope="module")
def sample():
    return parse_csv(SAMPLE)


def txn(amount, currency="ILS", category="misc", day=1, id=None, month=3):
    return Transaction(
        id=id or f"x{amount}{category}{day}",
        date=datetime.date(2026, month, day),
        amount=D(amount),
        currency=currency,
        category=category,
        memo="",
    )


def test_march_in_ils(sample):
    report = monthly_report(sample, "2026-03")
    assert (report.month, report.base, report.count) == ("2026-03", "ILS", 7)
    assert report.income == D("12925.00") and str(report.income) == "12925.00"
    assert report.expense == D("-3025.50")
    assert report.net == D("9899.50")
    assert report.categories == [
        CategoryTotal("salary", D("12000.00"), 1),
        CategoryTotal("rent", D("-1500.00"), 1),
        CategoryTotal("freelance", D("925.00"), 1),
        CategoryTotal("groceries", D("-760.50"), 2),
        CategoryTotal("software", D("-444.00"), 1),
        CategoryTotal("travel", D("-321.00"), 1),
    ]


def test_rates_constant():
    assert dict(RATES) == {"ILS": D("1"), "USD": D("3.70"), "EUR": D("4.00")}


def test_march_in_usd(sample):
    report = monthly_report(sample, "2026-03", base="USD")
    assert report.base == "USD"
    totals = {c.name: str(c.total) for c in report.categories}
    assert totals["salary"] == "3243.24"
    assert totals["freelance"] == "250.00"
    assert (str(report.income), str(report.expense), str(report.net)) == (
        "3493.24",
        "-817.70",
        "2675.54",
    )


def test_rounding_once_after_summing_half_even():
    assert str(monthly_report([txn("0.05")], "2026-03", base="EUR").income) == "0.01"
    three = [txn("0.05", day=d) for d in (1, 2, 3)]
    report = monthly_report(three, "2026-03", base="EUR")
    assert str(report.income) == "0.04"
    assert str(report.categories[0].total) == "0.04"


def test_figures_rounded_independently():
    # 0.0125 + 0.0125 exact in EUR: each figure is rounded from its own exact sum
    report = monthly_report([txn("0.05", day=1), txn("-0.05", day=2)], "2026-03", base="EUR")
    assert (str(report.income), str(report.expense), str(report.net)) == ("0.01", "-0.01", "0.00")


def test_two_places_always():
    report = monthly_report([txn("5", day=1), txn("-2", day=2)], "2026-03")
    assert (str(report.income), str(report.expense), str(report.net)) == ("5.00", "-2.00", "3.00")


def test_top_n(sample):
    report = monthly_report(sample, "2026-03", top=2)
    assert [c.name for c in report.categories] == ["salary", "rent"]
    assert (report.count, report.income, report.expense, report.net) == (
        7,
        D("12925.00"),
        D("-3025.50"),
        D("9899.50"),
    )
    assert len(monthly_report(sample, "2026-03", top=99).categories) == 6
    assert len(monthly_report(sample, "2026-03", top=None).categories) == 6


def test_ties_ordered_by_name():
    report = monthly_report(
        [txn("10", category="zeta", day=1), txn("-10", category="alpha", day=2), txn("3", category="mid", day=3)],
        "2026-03",
    )
    assert [c.name for c in report.categories] == ["alpha", "zeta", "mid"]


def test_empty_month_is_zero_report(sample):
    report = monthly_report(sample, "2026-05")
    assert report.count == 0
    assert report.income == report.expense == report.net == D("0.00")
    assert str(report.net) == "0.00"
    assert report.categories == []
    assert report.to_dict() == {
        "month": "2026-05",
        "base": "ILS",
        "count": 0,
        "income": "0.00",
        "expense": "0.00",
        "net": "0.00",
        "categories": [],
    }


def test_only_the_months_transactions(sample):
    report = monthly_report(sample, "2026-02")
    assert report.categories == [CategoryTotal("groceries", D("-99.99"), 1)]


def test_rates_are_a_parameter():
    rates = {"ILS": D(1), "USD": D(2), "EUR": D(4)}
    report = monthly_report([txn("10", currency="USD")], "2026-03", rates=rates)
    assert str(report.income) == "20.00"


@pytest.mark.parametrize("month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", "", None])
def test_bad_month_is_value_error(sample, month):
    with pytest.raises(ValueError) as info:
        monthly_report(sample, month)
    assert not isinstance(info.value, LedgerError)


def test_bad_base_and_top_are_value_errors(sample):
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", base="GBP")
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", top=0)
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", top=-1)
