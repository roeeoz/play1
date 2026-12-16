"""ELCODE-1 t3: ``python -m ledger report`` (Scenarios 19-25).

The command runs through the real entry point of the installed package.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = "tests/fixtures/ledger/sample.csv"
BAD_AMOUNT = "tests/fixtures/ledger/bad_amount.csv"


def run_ledger(*args):
    return subprocess.run(
        [sys.executable, "-m", "ledger", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )


# Scenario 19
def test_text_report():
    result = run_ledger("report", SAMPLE, "--month", "2026-03")
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout.splitlines() == [
        "month: 2026-03",
        "base: ILS",
        "transactions: 7",
        "income: 12925.00",
        "expense: -3025.50",
        "net: 9899.50",
        "categories:",
        "  salary: 12000.00 (1)",
        "  rent: -1500.00 (1)",
        "  freelance: 925.00 (1)",
        "  groceries: -760.50 (2)",
        "  software: -444.00 (1)",
        "  travel: -321.00 (1)",
    ]
    assert result.stdout.endswith("(1)\n")


# Scenario 20
def test_json_with_base_and_top():
    result = run_ledger("report", SAMPLE, "--month", "2026-03", "--base", "USD", "--top", "1", "--json")
    assert result.returncode == 0
    assert result.stderr == ""
    assert json.loads(result.stdout) == {
        "month": "2026-03",
        "base": "USD",
        "count": 7,
        "income": "3493.24",
        "expense": "-817.70",
        "net": "2675.54",
        "categories": [{"name": "salary", "total": "3243.24", "count": 1}],
    }


# Scenario 21
def test_empty_month():
    result = run_ledger("report", SAMPLE, "--month", "2026-05")
    assert result.returncode == 0
    assert result.stdout.splitlines()[-4:] == [
        "income: 0.00",
        "expense: 0.00",
        "net: 0.00",
        "categories: none",
    ]


# Scenario 22
@pytest.mark.parametrize(
    "args",
    [
        [],
        ["report", SAMPLE],
        ["report", SAMPLE, "--month", "2026-13"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "0"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "x"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "GBP"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "usd"],
        ["report", "tests/fixtures/ledger/no_such_file.csv", "--month", "2026-03"],
        ["report", "tests/fixtures/ledger", "--month", "2026-03"],
    ],
    ids=[
        "no-subcommand",
        "month-missing",
        "month-13",
        "top-0",
        "top-not-int",
        "base-gbp",
        "base-lowercase",
        "missing-file",
        "directory",
    ],
)
def test_usage_errors_exit_2(args):
    result = run_ledger(*args)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.strip() != ""


def test_base_defaults_to_ils():
    result = run_ledger("report", SAMPLE, "--month", "2026-03", "--json")
    assert json.loads(result.stdout)["base"] == "ILS"


# Scenario 23
def test_bad_row_exits_3_with_file_and_line():
    result = run_ledger("report", BAD_AMOUNT, "--month", "2026-03")
    assert result.returncode == 3
    assert result.stdout == ""
    assert result.stderr == (
        f"error: {BAD_AMOUNT}:3: amount '-2.505' has more than 2 decimal places\n"
    )


# Scenario 24
def test_report_help():
    result = run_ledger("report", "--help")
    assert result.returncode == 0
    assert "--month" in result.stdout
