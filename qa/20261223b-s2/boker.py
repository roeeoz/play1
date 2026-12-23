"""PLAY2-149: print "בוקר טוב" (good morning).

Usage: python3 qa/20261223b-s2/boker.py [--help]

Prints only the greeting, or with --help a single summary line, so the
output can be used inside shell substitution. Any other argument is
refused with one line on stderr and exit code 2. Standard library only.
"""

from __future__ import annotations

import sys

GREETING = "בוקר טוב"
HELP_LINE = 'שימוש: python3 qa/20261223b-s2/boker.py [--help] — מדפיס "בוקר טוב" לפלט הרגיל.'


def main(argv: list[str]) -> int:
    """Run the script with *argv* (the arguments after the program name)."""
    sys.stdout.reconfigure(encoding="utf-8")
    if not argv:
        print(GREETING)
        return 0
    if argv == ["--help"]:
        print(HELP_LINE)
        return 0
    other = next((arg for arg in argv if arg != "--help"), None)
    if other is None:
        message = "boker.py: error: --help takes no other arguments"
    else:
        message = f"boker.py: error: unrecognized argument: {other}"
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
