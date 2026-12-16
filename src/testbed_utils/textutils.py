"""Small text helpers.

Deliberately simple and genuinely extendable — canned Demerzel tasks add
functions here (see README.md).
"""

from __future__ import annotations

import re
import unicodedata

_SLUG_STRIP_RE = re.compile(r"[^\w\s-]")
_SLUG_COLLAPSE_RE = re.compile(r"[-\s]+")
_WORD_RE = re.compile(r"\S+")


def slugify(text: str) -> str:
    """Convert *text* to a lowercase, ASCII, hyphen-separated slug.

    >>> slugify("Hello, World!")
    'hello-world'
    """
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    stripped = _SLUG_STRIP_RE.sub("", ascii_text).strip().lower()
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


def headline(text: str) -> str:
    """Return *text* in title case.

    Each whitespace-separated word gets a title-case first character and
    lower-case rest; whitespace is kept exactly as given.

    >>> headline("they're  big WORLD")
    "They're  Big World"
    """
    return _WORD_RE.sub(lambda m: m[0].capitalize(), text)


def shout(text: str) -> str:
    """Return *text* upper-cased with an exclamation mark appended.

    >>> shout("hello")
    'HELLO!'
    """
    return text.upper() + "!"


def whisper(text: str) -> str:
    """Return *text* in lower case followed by three dots."""
    return text.lower() + "..."


def reverse_text(text: str) -> str:
    """Return *text* with its characters in reverse order.

    >>> reverse_text("hello")
    'olleh'
    """
    return text[::-1]
