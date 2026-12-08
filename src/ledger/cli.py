"""Command line: ``python -m ledger report FILE --month YYYY-MM``.

Exit codes: 0 success, 2 usage error (bad arguments or unreadable FILE),
3 data error (a bad row in FILE, reported by its line number).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from ledger.model import LedgerError
from ledger.parser import parse_csv
from ledger.report import MONTH_RE, RATES, MonthlyReport, monthly_report

EXIT_DATA_ERROR = 3


def _month(text: str) -> str:
    if not MONTH_RE.fullmatch(text):
        raise argparse.ArgumentTypeError(f"'{text}' is not YYYY-MM with a month of 01-12")
    return text


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not an integer") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"'{text}' must be at least 1")
    return value


def build_parser() -> tuple[argparse.ArgumentParser, argparse.ArgumentParser]:
    """Return the top-level parser and its ``report`` subparser."""
    parser = argparse.ArgumentParser(
        prog="ledger", description="Reports from a CSV ledger."
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)
    report = commands.add_parser(
        "report",
        help="total one month by category",
        description="Total one month of a CSV ledger by category in a base currency.",
    )
    report.add_argument("file", metavar="FILE", help="the CSV ledger (UTF-8)")
    report.add_argument(
        "--month", required=True, type=_month, metavar="YYYY-MM", help="the month to report"
    )
    report.add_argument(
        "--base",
        choices=sorted(RATES),
        default="ILS",
        help="currency to report in (default: %(default)s)",
    )
    report.add_argument(
        "--top", type=_positive_int, metavar="N", help="show only the N largest categories"
    )
    report.add_argument(
        "--json", action="store_true", help="print the report as a JSON object"
    )
    return parser, report


def format_text(report: MonthlyReport) -> str:
    """Render *report* as the plain-text lines the command prints."""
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
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser, report_parser = build_parser()
    args = parser.parse_args(argv)

    try:
        transactions = parse_csv(args.file)
    except LedgerError as exc:
        sys.stderr.write(f"error: {args.file}:{exc.line}: {exc.reason}\n")
        return EXIT_DATA_ERROR
    except UnicodeDecodeError:
        report_parser.error(f"cannot read '{args.file}': not valid UTF-8")
    except OSError as exc:
        report_parser.error(f"cannot open '{args.file}': {exc.strerror or exc}")

    report = monthly_report(transactions, args.month, args.base, top=args.top)
    if args.json:
        print(json.dumps(report.to_dict()))
    else:
        print(format_text(report))
    return 0
