"""Command line: ``python -m ledger report FILE --month YYYY-MM`` (ELCODE-1, t3).

Exit codes: 0 report printed; 2 usage error or FILE cannot be opened;
3 the ledger has a bad row (``error: FILE:LINE: reason`` on stderr).
"""

from __future__ import annotations

import argparse
import json
import sys

from ledger.model import CURRENCIES, LedgerError, parse_csv
from ledger.report import _MONTH_RE, MonthlyReport, monthly_report


def _month(text: str) -> str:
    if not _MONTH_RE.fullmatch(text):
        raise argparse.ArgumentTypeError(f"invalid month {text!r}: expected YYYY-MM with a month of 01-12")
    return text


def _top(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid top {text!r}: expected an integer") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"invalid top {text!r}: must be at least 1")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger", description="Reports from a CSV ledger.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    report = commands.add_parser(
        "report",
        help="total one month by category",
        description="Total one month of a CSV ledger by category, in a base currency.",
    )
    report.add_argument("file", metavar="FILE", help="ledger CSV file (UTF-8)")
    report.add_argument("--month", required=True, type=_month, help="month to report, as YYYY-MM")
    report.add_argument(
        "--base",
        choices=CURRENCIES,
        default="ILS",
        help="currency to report in (default: %(default)s)",
    )
    report.add_argument("--top", type=_top, default=None, help="show only the N largest categories")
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        transactions = parse_csv(args.file)
    except OSError as e:
        parser.exit(2, f"ledger report: error: cannot open {args.file}: {e.strerror or e}\n")
    except UnicodeDecodeError:
        sys.stderr.write(f"error: {args.file}: not UTF-8 text\n")
        return 3
    except LedgerError as e:
        sys.stderr.write(f"error: {args.file}:{e.line}: {e.reason}\n")
        return 3
    report = monthly_report(transactions, args.month, base=args.base, top=args.top)
    if args.json:
        sys.stdout.write(json.dumps(report.to_dict()) + "\n")
    else:
        sys.stdout.write(format_text(report))
    return 0
