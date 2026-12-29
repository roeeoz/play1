import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = "tests/fixtures/ledger/sample.csv"
BAD = "tests/fixtures/ledger/bad_amount.csv"


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "ledger", *args],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )


def test_text_report():
    p = run("report", SAMPLE, "--month", "2026-03")
    assert (p.returncode, p.stderr) == (0, "")
    assert p.stdout.splitlines() == [
        "month: 2026-03", "base: ILS", "transactions: 7",
        "income: 12925.00", "expense: -3025.50", "net: 9899.50", "categories:",
        "  salary: 12000.00 (1)", "  rent: -1500.00 (1)", "  freelance: 925.00 (1)",
        "  groceries: -760.50 (2)", "  software: -444.00 (1)", "  travel: -321.00 (1)",
    ]


def test_json_with_base_and_top():
    p = run("report", SAMPLE, "--month", "2026-03", "--base", "USD", "--top", "1", "--json")
    assert p.returncode == 0
    assert json.loads(p.stdout) == {
        "month": "2026-03", "base": "USD", "count": 7,
        "income": "3493.24", "expense": "-817.70", "net": "2675.54",
        "categories": [{"name": "salary", "total": "3243.24", "count": 1}],
    }


def test_empty_month():
    p = run("report", SAMPLE, "--month", "2026-05")
    assert p.returncode == 0
    assert p.stdout.splitlines()[-4:] == ["income: 0.00", "expense: 0.00", "net: 0.00", "categories: none"]


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["report", SAMPLE],
        ["report", SAMPLE, "--month", "2026-13"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "0"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "GBP"],
        ["report", "tests/fixtures/ledger/no_such_file.csv", "--month", "2026-03"],
    ],
)
def test_usage_errors_exit_2(args):
    p = run(*args)
    assert p.returncode == 2
    assert p.stdout == ""
    assert p.stderr.strip()


def test_data_error_exits_3():
    p = run("report", BAD, "--month", "2026-03")
    assert p.returncode == 3
    assert p.stdout == ""
    assert p.stderr == f"error: {BAD}:3: amount '-2.505' has more than 2 decimal places\n"


def test_file_not_utf8_exits_3(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes(b"id,date,amount,currency,category,memo\nx1,2026-03-01,-2.50,ILS,food,caf\xe9\n")
    p = run("report", str(path), "--month", "2026-03")
    assert p.returncode == 3
    assert p.stdout == ""
    assert p.stderr == f"error: {path}: not valid UTF-8\n"


def test_unclosed_quote_exits_3_with_line(tmp_path):
    path = tmp_path / "unclosed.csv"
    path.write_bytes(b'id,date,amount,currency,category,memo\nx1,2026-03-01,-2.50,ILS,food,"open\nx2,2026-03-02,-1.00,ILS,food,lost\n')
    p = run("report", str(path), "--month", "2026-03")
    assert p.returncode == 3
    assert p.stdout == ""
    assert p.stderr.startswith(f"error: {path}:2: malformed CSV: ")


def test_help_documents_month():
    p = run("report", "--help")
    assert p.returncode == 0
    assert "--month" in p.stdout
