import datetime
import pathlib
from decimal import Decimal

import pytest

from ledger import (
    RATES,
    CategoryTotal,
    LedgerError,
    Transaction,
    monthly_report,
    parse_csv,
)

FIXTURES = pathlib.Path(__file__).parent / "fixtures" / "ledger"


@pytest.fixture(scope="module")
def sample():
    return parse_csv(FIXTURES / "sample.csv")


def tx(amount, currency="ILS", category="c", day=1, id=None):
    return Transaction(
        id=id or f"{category}-{amount}-{day}",
        date=datetime.date(2026, 3, day),
        amount=Decimal(amount),
        currency=currency,
        category=category,
        memo="",
    )


def test_march_in_ils(sample):
    report = monthly_report(sample, "2026-03")

    assert (report.month, report.base, report.count) == ("2026-03", "ILS", 7)
    assert report.income == Decimal("12925.00")
    assert report.expense == Decimal("-3025.50")
    assert report.net == Decimal("9899.50")
    assert report.categories == [
        CategoryTotal("salary", Decimal("12000.00"), 1),
        CategoryTotal("rent", Decimal("-1500.00"), 1),
        CategoryTotal("freelance", Decimal("925.00"), 1),
        CategoryTotal("groceries", Decimal("-760.50"), 2),
        CategoryTotal("software", Decimal("-444.00"), 1),
        CategoryTotal("travel", Decimal("-321.00"), 1),
    ]


def test_rates_constant():
    assert dict(RATES) == {
        "ILS": Decimal("1"),
        "USD": Decimal("3.70"),
        "EUR": Decimal("4.00"),
    }


def test_march_in_usd(sample):
    report = monthly_report(sample, "2026-03", base="USD")
    totals = {c.name: str(c.total) for c in report.categories}

    assert report.base == "USD"
    assert totals["salary"] == "3243.24"
    assert totals["freelance"] == "250.00"
    assert (str(report.income), str(report.expense), str(report.net)) == (
        "3493.24",
        "-817.70",
        "2675.54",
    )


def test_rounding_once_after_summing_half_even():
    one = monthly_report([tx("0.05", day=1)], "2026-03", base="EUR")
    three = monthly_report(
        [tx("0.05", day=d) for d in (1, 2, 3)], "2026-03", base="EUR"
    )

    assert one.income == Decimal("0.01")
    assert three.income == Decimal("0.04")
    assert three.categories[0].total == Decimal("0.04")


def test_figures_rounded_independently():
    report = monthly_report(
        [tx("0.05", category="a", day=1), tx("-0.03", category="b", day=2)],
        "2026-03",
        base="EUR",
    )

    # exact: income 0.0125, expense -0.0075, net 0.005
    assert (str(report.income), str(report.expense), str(report.net)) == (
        "0.01",
        "-0.01",
        "0.00",
    )


def test_two_places_always():
    report = monthly_report([tx("5", day=1), tx("-2", day=2)], "2026-03")

    assert (str(report.income), str(report.expense), str(report.net)) == (
        "5.00",
        "-2.00",
        "3.00",
    )


def test_negative_rounded_zero_reads_zero():
    report = monthly_report([tx("-0.01", day=1)], "2026-03", base="EUR")

    assert str(report.expense) == "0.00"
    assert str(report.categories[0].total) == "0.00"


def test_top_n(sample):
    report = monthly_report(sample, "2026-03", top=2)

    assert [c.name for c in report.categories] == ["salary", "rent"]
    assert report.count == 7
    assert report.income == Decimal("12925.00")
    assert report.expense == Decimal("-3025.50")
    assert report.net == Decimal("9899.50")
    assert len(monthly_report(sample, "2026-03", top=99).categories) == 6
    assert len(monthly_report(sample, "2026-03", top=None).categories) == 6


def test_ties_ordered_by_name():
    report = monthly_report(
        [tx("-10", category="zeta", day=1), tx("10", category="alpha", day=2)],
        "2026-03",
    )

    assert [c.name for c in report.categories] == ["alpha", "zeta"]


def test_empty_month_is_zero_report(sample):
    report = monthly_report(sample, "2026-05")

    assert report.count == 0
    assert report.income == report.expense == report.net == Decimal("0.00")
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


def test_only_the_months_transactions_count(sample):
    report = monthly_report(sample, "2026-02")

    assert report.categories == [CategoryTotal("groceries", Decimal("-99.99"), 1)]


def test_rates_are_a_parameter():
    rates = {"ILS": Decimal(1), "USD": Decimal(2), "EUR": Decimal(4)}

    report = monthly_report([tx("10", currency="USD")], "2026-03", rates=rates)

    assert report.income == Decimal("20.00")


@pytest.mark.parametrize(
    "month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", ""]
)
def test_bad_month_is_value_error(sample, month):
    with pytest.raises(ValueError) as info:
        monthly_report(sample, month)
    assert not isinstance(info.value, LedgerError)


def test_bad_base_and_top_are_value_errors(sample):
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", base="GBP")
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", top=0)
    assert not issubclass(LedgerError, ValueError)
