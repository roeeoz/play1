"""ELCODE-1 t3: the real ``python -m ledger`` entry point (scenarios 19-25)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = "tests/fixtures/ledger/sample.csv"
BAD_AMOUNT = "tests/fixtures/ledger/bad_amount.csv"


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "ledger", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def test_text_report():
    result = run("report", SAMPLE, "--month", "2026-03")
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


def test_json_with_base_and_top():
    result = run("report", SAMPLE, "--month", "2026-03", "--base", "USD", "--top", "1", "--json")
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


def test_empty_month():
    result = run("report", SAMPLE, "--month", "2026-05")
    assert result.returncode == 0
    assert result.stdout.splitlines()[-4:] == [
        "income: 0.00",
        "expense: 0.00",
        "net: 0.00",
        "categories: none",
    ]


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["report", SAMPLE],
        ["report", SAMPLE, "--month", "2026-13"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "0"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "two"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "GBP"],
        ["report", "tests/fixtures/ledger/does-not-exist.csv", "--month", "2026-03"],
        ["report", "tests/fixtures/ledger", "--month", "2026-03"],
    ],
    ids=["no-subcommand", "no-month", "bad-month", "top-0", "top-nonint", "bad-base", "missing-file", "directory"],
)
def test_usage_errors_exit_2(args):
    result = run(*args)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.strip() != ""


def test_bad_row_exits_3():
    result = run("report", BAD_AMOUNT, "--month", "2026-03")
    assert result.returncode == 3
    assert result.stdout == ""
    assert result.stderr == (
        f"error: {BAD_AMOUNT}:3: amount '-2.505' has more than 2 decimal places\n"
    )


def test_not_utf8_exits_3(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes(b"id,date,amount,currency,category,memo\nt1,2026-03-01,1.00,ILS,caf\xe9,\n")
    result = run("report", str(path), "--month", "2026-03")
    assert result.returncode == 3
    assert result.stdout == ""
    assert result.stderr == f"error: {path}: not UTF-8 text\n"


def test_help_documents_month():
    result = run("report", "--help")
    assert result.returncode == 0
    assert "--month" in result.stdout
