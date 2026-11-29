"""The ``play1`` command: prints the package version with ``--version``."""

import sys

import testbed_utils

PROG = "play1"
USAGE = f"usage: {PROG} [--version]"


def main():
    # A plain argv check rather than argparse: argparse's two-line error output
    # and prefix abbreviation (--vers) would break the one-line contract.
    args = sys.argv[1:]
    if args in ([], ["-h"], ["--help"]):
        print(USAGE)
    elif args == ["--version"]:
        print(f"{PROG} {testbed_utils.__version__}")
    else:
        sys.stderr.write(f"{PROG}: error: unrecognized arguments: {' '.join(args)}\n")
        raise SystemExit(2)
