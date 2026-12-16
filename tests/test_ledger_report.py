"""ERECHK-1 t2: the monthly report (R3, R4)."""

import datetime
import itertools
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

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures" / "ledger"


@pytest.fixture(scope="module")
def sample():
    return parse_csv(FIXTURES / "sample.csv")


_IDS = itertools.count(1)


def tx(amount, currency="ILS", category="misc"):
    """A March 2026 transaction with a fresh id."""
    return Transaction(
        id=f"x{next(_IDS)}",
        date=datetime.date(2026, 3, 1),
        amount=Decimal(amount),
        currency=currency,
        category=category,
        memo="",
    )


def test_rates_constant():
    assert RATES == {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}


class TestMarchInIls:
    def test_totals(self, sample):
        report = monthly_report(sample, "2026-03")
        assert (report.month, report.base, report.count) == ("2026-03", "ILS", 7)
        assert report.income == Decimal("12925.00")
        assert report.expense == Decimal("-3025.50")
        assert report.net == Decimal("9899.50")

    def test_categories_by_absolute_total(self, sample):
        assert monthly_report(sample, "2026-03").categories == [
            CategoryTotal("salary", Decimal("12000.00"), 1),
            CategoryTotal("rent", Decimal("-1500.00"), 1),
            CategoryTotal("freelance", Decimal("925.00"), 1),
            CategoryTotal("groceries", Decimal("-760.50"), 2),
            CategoryTotal("software", Decimal("-444.00"), 1),
            CategoryTotal("travel", Decimal("-321.00"), 1),
        ]


class TestBaseCurrency:
    def test_usd_base(self, sample):
        report = monthly_report(sample, "2026-03", base="USD")
        assert report.base == "USD"
        totals = {c.name: c.total for c in report.categories}
        assert totals["salary"] == Decimal("3243.24")
        assert totals["freelance"] == Decimal("250.00")
        assert report.income == Decimal("3493.24")
        assert report.expense == Decimal("-817.70")
        assert report.net == Decimal("2675.54")

    def test_rates_are_a_parameter(self):
        rates = {"ILS": Decimal(1), "USD": Decimal(2), "EUR": Decimal(4)}
        report = monthly_report([tx("10", "USD")], "2026-03", rates=rates)
        assert report.income == Decimal("20.00")


class TestRounding:
    def test_single_amount_rounded_half_even(self):
        report = monthly_report([tx("0.05")], "2026-03", base="EUR")
        assert report.income == Decimal("0.01")

    def test_rounded_once_after_summing(self):
        report = monthly_report([tx("0.05") for _ in range(3)], "2026-03", base="EUR")
        assert report.income == Decimal("0.04")

    def test_figures_rounded_independently(self):
        # 0.0125 + (-0.0125) + 0.0125 EUR: income 0.025 -> 0.02, expense -> -0.01,
        # net 0.0125 -> 0.01; income + expense != net is allowed.
        txs = [tx("0.05", category="a"), tx("-0.05", category="b"), tx("0.05", category="a")]
        report = monthly_report(txs, "2026-03", base="EUR")
        assert (report.income, report.expense, report.net) == (
            Decimal("0.02"),
            Decimal("-0.01"),
            Decimal("0.01"),
        )
        assert report.categories == [
            CategoryTotal("a", Decimal("0.02"), 2),
            CategoryTotal("b", Decimal("-0.01"), 1),
        ]

    def test_two_places_always(self):
        report = monthly_report([tx("5"), tx("-2")], "2026-03")
        assert (str(report.income), str(report.expense), str(report.net)) == (
            "5.00",
            "-2.00",
            "3.00",
        )


class TestTop:
    def test_top_two(self, sample):
        report = monthly_report(sample, "2026-03", top=2)
        assert [c.name for c in report.categories] == ["salary", "rent"]
        assert report.count == 7
        assert report.income == Decimal("12925.00")
        assert report.expense == Decimal("-3025.50")
        assert report.net == Decimal("9899.50")

    @pytest.mark.parametrize("top", [None, 6, 100])
    def test_top_keeps_all(self, sample, top):
        assert len(monthly_report(sample, "2026-03", top=top).categories) == 6


class TestEdges:
    def test_ties_by_name(self):
        txs = [tx("-10", category="zeta"), tx("10", category="alpha"), tx("-10", category="mid")]
        names = [c.name for c in monthly_report(txs, "2026-03").categories]
        assert names == ["alpha", "mid", "zeta"]

    def test_empty_month(self, sample):
        report = monthly_report(sample, "2026-05")
        assert report.count == 0
        assert report.income == report.expense == report.net == Decimal("0.00")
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

    def test_only_the_month_counts(self, sample):
        assert monthly_report(sample, "2026-02").categories == [
            CategoryTotal("groceries", Decimal("-99.99"), 1)
        ]

    def test_to_dict_with_categories(self, sample):
        assert monthly_report(sample, "2026-03", base="USD", top=1).to_dict() == {
            "month": "2026-03",
            "base": "USD",
            "count": 7,
            "income": "3493.24",
            "expense": "-817.70",
            "net": "2675.54",
            "categories": [{"name": "salary", "total": "3243.24", "count": 1}],
        }

    def test_accepts_any_iterable(self, sample):
        assert monthly_report(iter(sample), "2026-03").count == 7


class TestArgumentErrors:
    @pytest.mark.parametrize(
        "month", ["2026-3", "2026-13", "2026-00", "March 2026", "202603", "", "2026-03\n"]
    )
    def test_bad_month(self, sample, month):
        with pytest.raises(ValueError) as info:
            monthly_report(sample, month)
        assert not isinstance(info.value, LedgerError)

    @pytest.mark.parametrize("base", ["GBP", "usd", ""])
    def test_unknown_base(self, sample, base):
        with pytest.raises(ValueError):
            monthly_report(sample, "2026-03", base=base)

    @pytest.mark.parametrize("top", [0, -1])
    def test_top_below_one(self, sample, top):
        with pytest.raises(ValueError):
            monthly_report(sample, "2026-03", top=top)

    def test_ledger_error_is_not_a_value_error(self):
        assert not issubclass(LedgerError, ValueError)
