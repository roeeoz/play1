"""Command line: ``python -m ledger report FILE --month YYYY-MM``."""

from __future__ import annotations

import argparse
import json
import sys

from ledger.model import LedgerError, parse_csv
from ledger.report import RATES, Report, monthly_report, parse_month

EXIT_DATA_ERROR = 3


def _month(text: str) -> str:
    try:
        parse_month(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None
    return text


def _top(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid integer: {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {value}")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Return the ``python -m ledger`` argument parser."""
    return _build_parsers()[0]


def _build_parsers() -> tuple[argparse.ArgumentParser, argparse.ArgumentParser]:
    """Return the top-level parser and its ``report`` subparser."""
    parser = argparse.ArgumentParser(
        prog="python -m ledger", description="Reports on a CSV ledger."
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    report = commands.add_parser(
        "report", help="total one month by category", description="Total one month by category."
    )
    report.add_argument("FILE", help="ledger CSV file (UTF-8)")
    report.add_argument("--month", required=True, type=_month, help="month to report, YYYY-MM")
    report.add_argument(
        "--base", choices=list(RATES), default="ILS", help="base currency (default: ILS)"
    )
    report.add_argument("--top", type=_top, help="show only the N largest categories")
    report.add_argument("--json", action="store_true", help="print the report as JSON")
    return parser, report


def format_text(report: Report) -> str:
    """Return the report as the text the command prints."""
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
    """Run the command line; return the process exit code."""
    parser, report_parser = _build_parsers()
    args = parser.parse_args(argv)
    try:
        transactions = parse_csv(args.FILE)
    except LedgerError as error:
        sys.stderr.write(f"error: {args.FILE}:{error.line}: {error.reason}\n")
        return EXIT_DATA_ERROR
    except UnicodeDecodeError:
        report_parser.error(f"cannot read {args.FILE}: not valid UTF-8")
    except OSError as error:
        report_parser.error(f"cannot open {args.FILE}: {error.strerror or error}")
    report = monthly_report(transactions, args.month, args.base, top=args.top)
    if args.json:
        sys.stdout.write(json.dumps(report.to_dict()) + "\n")
    else:
        sys.stdout.write(format_text(report))
    return 0
