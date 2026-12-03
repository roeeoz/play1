"""Command-line interface: ``python -m unitconv VALUE FROM TO [--json]``."""

import argparse
import json
import sys

from unitconv.convert import convert, format_number, parse_value
from unitconv.table import ConversionError, normalize_unit, units_by_category

PROG = "python -m unitconv"


def _epilog() -> str:
    lines = ["supported units (case-insensitive):"]
    for category, units in units_by_category().items():
        lines.append(f"  {category:<12} {' '.join(units)}")
    lines += [
        "",
        "volumes are US customary (gal, qt, pt, cup, floz, tsp, tbsp).",
        "",
        "examples:",
        f"  {PROG} 5 km mi",
        f"  {PROG} -40 c f",
        f"  {PROG} 2 cup ml --json",
        f"  {PROG} -- -1e3 m km    (put -- before a negative value in e-notation)",
        "",
        "bad input prints an error on stderr and exits with code 2.",
    ]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Convert a value between units of length, mass, temperature or volume.",
        epilog=_epilog(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("value", help="the number to convert, e.g. 5, -40, 2.5 or 1e3")
    parser.add_argument("from_unit", metavar="FROM", help="the unit to convert from, e.g. km")
    parser.add_argument("to_unit", metavar="TO", help="the unit to convert to, e.g. mi")
    parser.add_argument("--json", action="store_true", help="print the result as a JSON object")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        value = parse_value(args.value)
        from_unit = normalize_unit(args.from_unit)
        to_unit = normalize_unit(args.to_unit)
        category, result = convert(value, from_unit, to_unit)
    except ConversionError as exc:
        print(f"{PROG}: error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(
            json.dumps(
                {
                    "value": value,
                    "from": from_unit,
                    "to": to_unit,
                    "category": category,
                    "result": result,
                }
            )
        )
    else:
        print(f"{format_number(value)} {from_unit} = {format_number(result)} {to_unit}")
    return 0
