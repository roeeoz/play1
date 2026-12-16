"""Command line: ``python -m ledger report`` (ELCODE-1, work item t3).

Exit codes: 0 success, 2 usage error (including a FILE that cannot be
opened), 3 a bad row in the ledger.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from ledger.model import CURRENCIES, LedgerError, parse_csv
from ledger.report import MonthlyReport, is_month, monthly_report

EXIT_DATA_ERROR = 3


def _month(text: str) -> str:
    if not is_month(text):
        raise argparse.ArgumentTypeError(f"expected YYYY-MM with a month of 01-12, got {text!r}")
    return text


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected an integer, got {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {value}")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m ledger", description="Reports over a CSV ledger."
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    report = commands.add_parser(
        "report",
        help="total one month by category",
        description="Total one month of a CSV ledger by category in a base currency.",
    )
    report.add_argument("file", metavar="FILE", help="ledger CSV file (UTF-8)")
    report.add_argument(
        "--month", required=True, type=_month, metavar="YYYY-MM", help="month to report, e.g. 2026-03"
    )
    report.add_argument(
        "--base",
        choices=CURRENCIES,
        default="ILS",
        help="currency to report in (default: %(default)s)",
    )
    report.add_argument(
        "--top", type=_positive_int, metavar="N", help="show only the N largest categories"
    )
    report.add_argument("--json", action="store_true", help="print the report as JSON")
    return parser


def format_text(report: MonthlyReport) -> str:
    lines = [
        f"month: {report.month}",
        f"base: {report.base}",
        f"transactions: {report.count}",
        f"income: {report.income}",
        f"expense: {report.expense}",
        f"net: {report.net}",
    ]
    if report.categories:
        lines.append("categories:")
        lines.extend(f"  {c.name}: {c.total} ({c.count})" for c in report.categories)
    else:
        lines.append("categories: none")
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        transactions = parse_csv(args.file)
    except OSError as e:
        parser.error(f"cannot open {args.file}: {e.strerror or e}")
    except LedgerError as e:
        sys.stderr.write(f"error: {args.file}:{e.line}: {e.reason}\n")
        return EXIT_DATA_ERROR
    report = monthly_report(transactions, args.month, base=args.base, top=args.top)
    if args.json:
        output = json.dumps(report.to_dict(), indent=2) + "\n"
    else:
        output = format_text(report)
    sys.stdout.write(output)
    return 0
