"""ERECHK-1 t3: ``python -m ledger report`` (R5), driven through the real entry point."""

import json
import pathlib
import subprocess
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SAMPLE = "tests/fixtures/ledger/sample.csv"
BAD_AMOUNT = "tests/fixtures/ledger/bad_amount.csv"


def run(*args, cwd=REPO_ROOT):
    result = subprocess.run(
        [sys.executable, "-m", "ledger", *map(str, args)],
        capture_output=True,
        text=True,
        timeout=30,
        cwd=cwd,
    )
    return result.returncode, result.stdout, result.stderr


def test_text_report():
    code, stdout, stderr = run("report", SAMPLE, "--month", "2026-03")
    assert code == 0
    assert stderr == ""
    assert stdout.splitlines() == [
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
    assert stdout.endswith("(1)\n")


def test_json_with_base_and_top():
    code, stdout, stderr = run(
        "report", SAMPLE, "--month", "2026-03", "--base", "USD", "--top", "1", "--json"
    )
    assert (code, stderr) == (0, "")
    assert json.loads(stdout) == {
        "month": "2026-03",
        "base": "USD",
        "count": 7,
        "income": "3493.24",
        "expense": "-817.70",
        "net": "2675.54",
        "categories": [{"name": "salary", "total": "3243.24", "count": 1}],
    }


def test_empty_month():
    code, stdout, _ = run("report", SAMPLE, "--month", "2026-05")
    assert code == 0
    assert stdout.splitlines()[-4:] == [
        "income: 0.00",
        "expense: 0.00",
        "net: 0.00",
        "categories: none",
    ]


def test_explicit_base_ils_matches_default():
    assert run("report", SAMPLE, "--month", "2026-03", "--base", "ILS") == run(
        "report", SAMPLE, "--month", "2026-03"
    )


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["report", SAMPLE],
        ["report", SAMPLE, "--month", "2026-13"],
        ["report", SAMPLE, "--month", "2026-3"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "0"],
        ["report", SAMPLE, "--month", "2026-03", "--top", "x"],
        ["report", SAMPLE, "--month", "2026-03", "--base", "GBP"],
        ["report", "tests/fixtures/ledger/no-such-file.csv", "--month", "2026-03"],
        ["report", "tests/fixtures/ledger", "--month", "2026-03"],
    ],
    ids=[
        "no-subcommand",
        "no-month",
        "month-13",
        "month-unpadded",
        "top-0",
        "top-not-int",
        "base-gbp",
        "missing-file",
        "directory",
    ],
)
def test_usage_errors_exit_2(args):
    code, stdout, stderr = run(*args)
    assert code == 2
    assert stdout == ""
    assert stderr.strip()


def test_undecodable_file_exits_2(tmp_path):
    path = tmp_path / "latin1.csv"
    path.write_bytes(b"id,date,amount,currency,category,memo\nx1,2026-03-01,5,ILS,caf\xe9,m\n")
    code, stdout, stderr = run("report", path, "--month", "2026-03")
    assert (code, stdout) == (2, "")
    assert "not valid UTF-8" in stderr


def test_bad_row_exits_3():
    code, stdout, stderr = run("report", BAD_AMOUNT, "--month", "2026-03")
    assert code == 3
    assert stdout == ""
    assert stderr == (
        f"error: {BAD_AMOUNT}:3: amount '-2.505' has more than 2 decimal places\n"
    )


def test_bad_row_names_file_as_given():
    code, _, stderr = run(
        "report", "ledger/bad_amount.csv", "--month", "2026-03",
        cwd=REPO_ROOT / "tests" / "fixtures",
    )
    assert code == 3
    assert stderr.startswith("error: ledger/bad_amount.csv:3: ")


def test_help_documents_month():
    code, stdout, _ = run("report", "--help")
    assert code == 0
    assert "--month" in stdout
