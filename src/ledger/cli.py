"""Command line: ``python -m ledger report FILE --month YYYY-MM``."""

from __future__ import annotations

import argparse
import json
import sys

from ledger.model import CURRENCIES, LedgerError
from ledger.parser import parse_csv
from ledger.report import monthly_report, validate_month


def _month(text: str) -> str:
    try:
        return validate_month(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid month {text!r}: expected YYYY-MM with a month of 01-12"
        ) from None


def _top(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(
            f"invalid top {text!r}: expected an integer of at least 1"
        )
    return value


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m ledger", description="Reports from a CSV ledger."
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    commands.required = True
    report = commands.add_parser(
        "report",
        help="total one month by category",
        description="Total one month of a CSV ledger by category in a base currency.",
    )
    report.add_argument("file", metavar="FILE", help="the ledger CSV file")
    report.add_argument(
        "--month", required=True, type=_month, help="the month to report, YYYY-MM"
    )
    report.add_argument(
        "--base",
        choices=CURRENCIES,
        default="ILS",
        help="the currency to report in (default: ILS)",
    )
    report.add_argument(
        "--top", type=_top, help="show only the N largest categories"
    )
    report.add_argument(
        "--json", action="store_true", help="print the report as a JSON object"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        transactions = parse_csv(args.file)
    except LedgerError as exc:
        sys.stderr.write(f"error: {args.file}:{exc.line}: {exc.reason}\n")
        return 3
    except (OSError, UnicodeDecodeError) as exc:
        parser.error(f"cannot read {args.file}: {exc}")
    report = monthly_report(transactions, args.month, base=args.base, top=args.top)

    if args.json:
        output = json.dumps(report.to_dict()) + "\n"
    else:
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
            lines.extend(
                f"  {c.name}: {c.total} ({c.count})" for c in report.categories
            )
        else:
            lines.append("categories: none")
        output = "\n".join(lines) + "\n"
    sys.stdout.write(output)
    return 0
