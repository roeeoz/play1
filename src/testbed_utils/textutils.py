"""Small text helpers.

Deliberately simple and genuinely extendable — canned Demerzel tasks add
functions here (see README.md).
"""

from __future__ import annotations

import re
import unicodedata

_SLUG_STRIP_RE = re.compile(r"[^\w\s-]")
_SLUG_COLLAPSE_RE = re.compile(r"[-\s]+")


def _slug_char(c: str) -> str:
    if c.isalpha() or unicodedata.category(c).startswith("M"):
        return c
    ascii_c = unicodedata.normalize("NFKD", c).encode("ascii", "ignore").decode("ascii")
    return _SLUG_STRIP_RE.sub("", ascii_c)


def slugify(text: str) -> str:
    """Convert *text* to a lowercase, hyphen-separated slug.

    Letters and combining marks of any script are kept (NFC-composed,
    lowercased). Other characters are reduced to ASCII as before, and
    punctuation is removed.

    >>> slugify("Hello, World!")
    'hello-world'
    >>> slugify("Café")
    'café'
    """
    kept = unicodedata.normalize("NFC", "".join(map(_slug_char, text)))
    return _SLUG_COLLAPSE_RE.sub("-", kept.strip().lower())


def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate *text* to at most *max_length* characters, appending *suffix*.

    The suffix counts toward the limit. Text that already fits is returned
    unchanged.

    >>> truncate("hello world", 8)
    'hello...'
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(text) <= max_length:
        return text
    if max_length <= len(suffix):
        return suffix[:max_length]
    return text[: max_length - len(suffix)] + suffix


def word_count(text: str) -> int:
    """Count whitespace-separated words in *text*.

    >>> word_count("the quick  brown fox")
    4
    """
    return len(text.split())
