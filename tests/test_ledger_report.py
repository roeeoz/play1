"""Tests for the monthly report (ELCODE-1 t2, scenarios 9-18)."""

from __future__ import annotations

import decimal
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from ledger import RATES, CategoryTotal, LedgerError, Transaction, monthly_report, parse_csv

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ledger"
D = Decimal


@pytest.fixture(scope="module")
def sample() -> list[Transaction]:
    return parse_csv(FIXTURES / "sample.csv")


def tx(amount: str, currency: str = "ILS", category: str = "misc", n: int = 0) -> Transaction:
    return Transaction(f"x{n}", date(2026, 3, 1 + n), D(amount), currency, category, "")


def test_march_in_ils(sample):
    report = monthly_report(sample, "2026-03")
    assert (report.month, report.base, report.count) == ("2026-03", "ILS", 7)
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


def test_rounding_happens_once_after_summing():
    one = monthly_report([tx("0.05")], "2026-03", base="EUR")
    assert one.income == D("0.01")
    three = monthly_report([tx("0.05", n=i) for i in range(3)], "2026-03", base="EUR")
    assert str(three.income) == "0.04"
    assert str(three.net) == "0.04"
    assert three.categories == [CategoryTotal("misc", D("0.04"), 3)]


def test_two_places_always():
    report = monthly_report([tx("5", n=0), tx("-2", n=1)], "2026-03")
    assert (str(report.income), str(report.expense), str(report.net)) == ("5.00", "-2.00", "3.00")


def test_top_n(sample):
    report = monthly_report(sample, "2026-03", top=2)
    assert [c.name for c in report.categories] == ["salary", "rent"]
    assert report.count == 7
    assert report.net == D("9899.50")
    assert len(monthly_report(sample, "2026-03", top=99).categories) == 6
    assert len(monthly_report(sample, "2026-03", top=None).categories) == 6


def test_ties_order_by_name():
    report = monthly_report([tx("-10", category="b", n=0), tx("10", category="a", n=1)], "2026-03")
    assert [c.name for c in report.categories] == ["a", "b"]


def test_empty_month_is_zero_report(sample):
    report = monthly_report(sample, "2026-05")
    assert report.count == 0
    assert report.income == report.expense == report.net == D("0.00")
    assert str(report.income) == "0.00"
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
    report = monthly_report([tx("10", currency="USD")], "2026-03", rates=rates)
    assert str(report.income) == "20.00"


def test_to_dict_amounts_are_strings(sample):
    data = monthly_report(sample, "2026-03", base="USD", top=1).to_dict()
    assert data["categories"] == [{"name": "salary", "total": "3243.24", "count": 1}]


@pytest.mark.parametrize("month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", ""])
def test_bad_month_is_value_error(sample, month):
    with pytest.raises(ValueError) as info:
        monthly_report(sample, month)
    assert not isinstance(info.value, LedgerError)


@pytest.mark.parametrize(
    "kwargs", [{"base": "GBP"}, {"base": "usd"}, {"top": 0}, {"top": -1}]
)
def test_bad_base_or_top_is_value_error(sample, kwargs):
    with pytest.raises(ValueError) as info:
        monthly_report(sample, "2026-03", **kwargs)
    assert not isinstance(info.value, LedgerError)


def test_negative_sum_rounding_to_zero_keeps_its_sign():
    report = monthly_report([tx("-0.01")], "2026-03", base="EUR")
    assert str(report.expense) == "-0.00"
    assert str(report.net) == "-0.00"
    assert str(report.income) == "0.00"
    assert [str(c.total) for c in report.categories] == ["-0.00"]


def test_result_ignores_the_callers_decimal_context(sample):
    expected = monthly_report(sample, "2026-03", base="USD")
    with decimal.localcontext() as ctx:
        ctx.prec = 3
        ctx.rounding = decimal.ROUND_FLOOR
        ctx.traps[decimal.Inexact] = True
        ctx.traps[decimal.Rounded] = True
        assert monthly_report(sample, "2026-03", base="USD") == expected
        cancel = monthly_report([tx("10", n=0), tx("-10", n=1)], "2026-03")
        assert str(cancel.net) == "0.00"
        assert str(monthly_report([tx("0.05")], "2026-03", base="EUR").income) == "0.01"
