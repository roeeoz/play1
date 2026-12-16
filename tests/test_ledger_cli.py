"""Tests for ``python -m ledger`` (ELCODE-1 t3, scenarios 19-25).

The command is driven through the installed package with a real subprocess.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = "tests/fixtures/ledger/sample.csv"
BAD_AMOUNT = "tests/fixtures/ledger/bad_amount.csv"


def run(*args: str, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "ledger", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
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


@pytest.mark.parametrize("base", ["ILS", "USD", "EUR"])
def test_every_base_is_accepted(base):
    result = run("report", SAMPLE, "--month", "2026-03", "--base", base)
    assert result.returncode == 0
    assert f"base: {base}\n" in result.stdout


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
        ["report", SAMPLE, "--month", "2026-03", "--top", "x"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "GBP"],
        ["report", "tests/fixtures/ledger/no-such-file.csv", "--month", "2026-03"],
        ["report", "tests/fixtures/ledger", "--month", "2026-03"],
    ],
)
def test_usage_errors_exit_2(args):
    result = run(*args)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.strip() != ""


def test_non_utf8_file_is_a_usage_error(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes(b"id,date,amount,currency,category,memo\nx,2026-03-01,1,ILS,caf\xe9,\n")
    result = run("report", str(path), "--month", "2026-03")
    assert result.returncode == 2
    assert result.stdout == ""
    assert "not valid UTF-8" in result.stderr


def test_data_error_exits_3():
    result = run("report", BAD_AMOUNT, "--month", "2026-03")
    assert result.returncode == 3
    assert result.stdout == ""
    assert result.stderr == (
        f"error: {BAD_AMOUNT}:3: amount '-2.505' has more than 2 decimal places\n"
    )


def test_unterminated_quote_exits_3(tmp_path):
    path = tmp_path / "open_quote.csv"
    path.write_text(
        "id,date,amount,currency,category,memo\n"
        't1,2026-03-01,100.00,ILS,misc,"lunch\n'
        "t2,2026-03-02,-50.00,ILS,misc,\n",
        encoding="utf-8",
    )
    result = run("report", str(path), "--month", "2026-03")
    assert result.returncode == 3
    assert result.stdout == ""
    assert result.stderr == f"error: {path}:2: malformed CSV: unexpected end of data\n"


def test_help_documents_month():
    result = run("report", "--help")
    assert result.returncode == 0
    assert "--month" in result.stdout
