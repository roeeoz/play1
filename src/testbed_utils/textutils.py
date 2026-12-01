"""Small text helpers.

Deliberately simple and genuinely extendable — canned Demerzel tasks add
functions here (see README.md).
"""

from __future__ import annotations

import re
import unicodedata

_SLUG_STRIP_RE = re.compile(r"[^\w\s-]")
_SLUG_COLLAPSE_RE = re.compile(r"[-\s]+")


def _slug_chars(text: str):
    """Yield *text* NFC-normalized, letters (and the marks that follow them)
    as written, every other character reduced to its ASCII form as before."""
    after_letter = False
    for ch in unicodedata.normalize("NFC", text):
        category = unicodedata.category(ch)[0]
        if category == "L" or (category == "M" and after_letter):
            after_letter = True
            yield ch
        else:
            after_letter = False
            yield unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii")


def _keep_mark(match: re.Match[str]) -> str:
    # Only marks that follow a letter survive _slug_chars; \w does not match them.
    ch = match.group()
    return ch if unicodedata.category(ch)[0] == "M" else ""


def slugify(text: str) -> str:
    """Convert *text* to a lowercase, hyphen-separated slug.

    Letters in any script are kept as they are, with their accents and other
    marks; other non-ASCII characters are reduced to ASCII or dropped.

    >>> slugify("Hello, World!")
    'hello-world'
    """
    slug_text = "".join(_slug_chars(text))
    stripped = _SLUG_STRIP_RE.sub(_keep_mark, slug_text).strip().lower()
    return _SLUG_COLLAPSE_RE.sub("-", stripped)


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
