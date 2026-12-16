"""ELCODE-1 t2: monthly report (Scenarios 9-18)."""

import datetime
import itertools
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import (
    RATES,
    CategoryTotal,
    LedgerError,
    MonthlyReport,
    Transaction,
    monthly_report,
    parse_csv,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "tests" / "fixtures" / "ledger" / "sample.csv"
D = Decimal


@pytest.fixture(scope="module")
def sample():
    return parse_csv(SAMPLE)


_ids = itertools.count(1)


def tx(amount, currency="ILS", category="c"):
    """A March 2026 transaction."""
    return Transaction(f"x{next(_ids)}", datetime.date(2026, 3, 1), D(amount), currency, category, "")


def test_rates_constant():
    assert RATES == {"ILS": D("1"), "USD": D("3.70"), "EUR": D("4.00")}


# Scenario 9
def test_march_in_ils(sample):
    report = monthly_report(sample, "2026-03")
    assert isinstance(report, MonthlyReport)
    assert report.month == "2026-03"
    assert report.base == "ILS"
    assert report.count == 7
    assert report.income == D("12925.00")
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


# Scenario 10
def test_march_in_usd(sample):
    report = monthly_report(sample, "2026-03", base="USD")
    assert report.base == "USD"
    totals = {c.name: c.total for c in report.categories}
    assert totals["salary"] == D("3243.24")
    assert totals["freelance"] == D("250.00")
    assert str(totals["freelance"]) == "250.00"
    assert report.income == D("3493.24")
    assert report.expense == D("-817.70")
    assert report.net == D("2675.54")


# Scenario 11
def test_rounding_once_single():
    assert monthly_report([tx("0.05")], "2026-03", base="EUR").income == D("0.01")


def test_rounding_once_after_summing():
    report = monthly_report([tx("0.05"), tx("0.05"), tx("0.05")], "2026-03", base="EUR")
    assert report.income == D("0.04")
    assert report.categories == [CategoryTotal("c", D("0.04"), 3)]


def test_figures_rounded_independently():
    # Each figure is its own exact sum rounded once; they need not add up.
    report = monthly_report([tx("0.07", category="a"), tx("-0.03", category="b")], "2026-03", base="EUR")
    # income 0.0175 -> 0.02, expense -0.0075 -> -0.01, net 0.0100 -> 0.01
    assert (report.income, report.expense, report.net) == (D("0.02"), D("-0.01"), D("0.01"))
    report = monthly_report([tx("0.05", category="a"), tx("-0.03", category="b")], "2026-03", base="EUR")
    # income 0.0125 -> 0.01, expense -0.0075 -> -0.01, net 0.0050 -> 0.00 (half to even)
    assert (report.income, report.expense, report.net) == (D("0.01"), D("-0.01"), D("0.00"))


def test_rounding_independent_of_global_context():
    import decimal

    with decimal.localcontext() as ctx:
        ctx.prec = 3
        ctx.rounding = decimal.ROUND_UP
        report = monthly_report([tx("12000.00"), tx("0.05")], "2026-03", base="EUR")
    assert report.income == D("3000.01")


# Scenario 12
def test_two_places_always():
    report = monthly_report([tx("5"), tx("-2")], "2026-03")
    assert (str(report.income), str(report.expense), str(report.net)) == ("5.00", "-2.00", "3.00")
    assert [str(c.total) for c in report.categories] == ["3.00"]


# Scenario 13
def test_top_n(sample):
    report = monthly_report(sample, "2026-03", top=2)
    assert [c.name for c in report.categories] == ["salary", "rent"]
    assert report.count == 7
    assert report.income == D("12925.00")
    assert report.expense == D("-3025.50")
    assert report.net == D("9899.50")


@pytest.mark.parametrize("top", [6, 99, None])
def test_top_large_or_none_keeps_all(sample, top):
    assert len(monthly_report(sample, "2026-03", top=top).categories) == 6


# Scenario 14
def test_ties_ordered_by_name():
    report = monthly_report(
        [tx("-10", category="zeta"), tx("10", category="beta"), tx("-10", category="alpha")],
        "2026-03",
    )
    assert [c.name for c in report.categories] == ["alpha", "beta", "zeta"]


# Scenario 15
def test_empty_month_is_zero_report(sample):
    report = monthly_report(sample, "2026-05")
    assert report.count == 0
    assert report.income == report.expense == report.net == D("0.00")
    assert str(report.income) == str(report.expense) == str(report.net) == "0.00"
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


def test_to_dict_categories(sample):
    data = monthly_report(sample, "2026-03", base="USD", top=1).to_dict()
    assert list(data) == ["month", "base", "count", "income", "expense", "net", "categories"]
    assert data["categories"] == [{"name": "salary", "total": "3243.24", "count": 1}]


# Scenario 16
def test_only_the_months_transactions(sample):
    report = monthly_report(sample, "2026-02")
    assert report.categories == [CategoryTotal("groceries", D("-99.99"), 1)]
    assert report.count == 1


# Scenario 17
def test_rates_are_a_parameter():
    rates = {"ILS": D(1), "USD": D(2), "EUR": D(4)}
    assert monthly_report([tx("10", "USD")], "2026-03", rates=rates).income == D("20.00")


# Scenario 18
@pytest.mark.parametrize("month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", "", "2026-03 ", "２０２６-03"])
def test_bad_month_raises_value_error(sample, month):
    with pytest.raises(ValueError) as excinfo:
        monthly_report(sample, month)
    assert not isinstance(excinfo.value, LedgerError)


def test_bad_base_raises_value_error(sample):
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", base="GBP")


@pytest.mark.parametrize("top", [0, -1])
def test_bad_top_raises_value_error(sample, top):
    with pytest.raises(ValueError):
        monthly_report(sample, "2026-03", top=top)


def test_ledger_error_is_not_a_value_error():
    assert not issubclass(LedgerError, ValueError)
