"""Page count of one PDF file: the ``pdf-pages`` command.

Every message the command shows is written for accountants, in plain words:
no technical text, and never the PDF reader's own error wording.
"""

from __future__ import annotations

import logging
import sys
import warnings

from pypdf import PdfReader

HELP_LINE = "Counts the pages of a PDF file."
REFUSAL_LINE = "Please give just one file name."
UNREADABLE_TEMPLATE = "This file could not be read: {name}"


class UnreadablePdfError(Exception):
    """The file's page count cannot be trusted (missing, damaged, locked...)."""


def count_pages(path: str) -> int:
    """Return the number of pages of the PDF at *path*.

    Raises ``UnreadablePdfError`` when the file does not exist, cannot be
    opened, is not a PDF, is damaged, or is password-protected. The file is
    read in strict mode, so a damaged page tree is refused rather than
    miscounted.
    """
    # pypdf logs through child loggers ("pypdf._reader", ...), which ignore
    # the parent's ``disabled`` flag but inherit its level: raising the level
    # keeps every pypdf message off the accountant's screen.
    logger = logging.getLogger("pypdf")
    previous_level = logger.level
    logger.setLevel(logging.CRITICAL + 1)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                reader = PdfReader(path, strict=True)
                if reader.is_encrypted:
                    raise UnreadablePdfError(path)
                return len(reader.pages)
            except UnreadablePdfError:
                raise
            except Exception as exc:  # any reader failure means "unreadable"
                raise UnreadablePdfError(path) from exc
    finally:
        logger.setLevel(previous_level)


def main() -> None:
    args = sys.argv[1:]

    if args == ["--help"]:
        print(HELP_LINE)
        sys.exit(0)

    if len(args) != 1 or args[0].startswith("-"):
        print(REFUSAL_LINE, file=sys.stderr)
        sys.exit(2)

    name = args[0]
    try:
        pages = count_pages(name)
    except UnreadablePdfError:
        print(UNREADABLE_TEMPLATE.format(name=name), file=sys.stderr)
        sys.exit(1)

    print(pages)
    sys.exit(0)


if __name__ == "__main__":
    main()
