"""Console script: print the number of words, or of lines, in a file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from testbed_utils.textutils import word_count

# Keep at or under 76 characters so argparse prints it on one line at 80 columns.
_DESCRIPTION = "Print the number of whitespace-separated words (or lines) in a file."


def main():
    parser = argparse.ArgumentParser(prog="testbed-wordcount", description=_DESCRIPTION)
    parser.add_argument("path", help="file to count")
    parser.add_argument(
        "--lines",
        action="store_true",
        help="print the number of lines instead; a last line without a newline counts",
    )
    args = parser.parse_args()
    try:
        # utf-8-sig drops a leading BOM, which str.split() would count as a word.
        # Counting line by line keeps memory flat on large files; newlines are
        # whitespace, so the total equals word_count() of the whole text.
        with Path(args.path).open(encoding="utf-8-sig", errors="replace") as fh:
            if args.lines:
                count = sum(1 for _ in fh)
            else:
                count = sum(word_count(line) for line in fh)
    except OSError as exc:
        reason = exc.strerror or str(exc)
        print(f"Error: cannot read '{args.path}': {reason}", file=sys.stderr)
        sys.exit(2)
    print(count)
