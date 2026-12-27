"""Console script: print the number of words in a file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from testbed_utils.textutils import word_count

# Keep at or under 76 characters so argparse prints it on one line at 80 columns.
_DESCRIPTION = "Print the number of whitespace-separated words in a file."


def main():
    parser = argparse.ArgumentParser(prog="testbed-wordcount", description=_DESCRIPTION)
    parser.add_argument("path", help="file to count the words of")
    args = parser.parse_args()
    try:
        text = Path(args.path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        reason = exc.strerror or str(exc)
        print(f"Error: cannot read '{args.path}': {reason}", file=sys.stderr)
        sys.exit(2)
    print(word_count(text))
