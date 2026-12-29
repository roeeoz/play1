"""Command line: ``python -m ledger report FILE --month YYYY-MM``."""

from __future__ import annotations

import argparse
import json
import sys

from ledger.model import LedgerError
from ledger.parser import parse_csv
from ledger.report import RATES, MonthlyReport, monthly_report, validate_month


def _month(text: str) -> str:
    try:
        return validate_month(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid month '{text}': expected YYYY-MM with a month of 01-12"
        ) from None


def _top(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"invalid top '{text}': expected an integer of at least 1")
    return value


def _build_parser() -> tuple[argparse.ArgumentParser, argparse.ArgumentParser]:
    parser = argparse.ArgumentParser(prog="ledger", description="Reports from a CSV ledger.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    report = commands.add_parser(
        "report",
        help="total one month by category",
        description="Total one month of a CSV ledger by category, in a base currency.",
    )
    report.add_argument("file", metavar="FILE", help="the ledger CSV file (UTF-8)")
    report.add_argument("--month", required=True, type=_month, metavar="YYYY-MM", help="the month to report, e.g. 2026-03")
    report.add_argument("--base", choices=list(RATES), default="ILS", help="the currency to report in (default: ILS)")
    report.add_argument("--top", type=_top, default=None, metavar="N", help="show only the N largest categories")
    report.add_argument("--json", action="store_true", help="print the report as JSON")
    return parser, report


def _format_text(report: MonthlyReport) -> str:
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


def main(argv: list[str] | None = None) -> int:
    parser, report_parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        transactions = parse_csv(args.file)
    except LedgerError as error:
        sys.stderr.write(f"error: {args.file}:{error.line}: {error.reason}\n")
        return 3
    except UnicodeDecodeError:
        sys.stderr.write(f"error: {args.file}: not valid UTF-8\n")
        return 3
    except OSError as error:
        report_parser.error(f"cannot open '{args.file}': {error.strerror}")

    report = monthly_report(transactions, args.month, base=args.base, top=args.top)
    if args.json:
        sys.stdout.write(json.dumps(report.to_dict(), indent=2) + "\n")
    else:
        sys.stdout.write(_format_text(report))
    return 0
