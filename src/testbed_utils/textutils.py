"""Small text helpers.

Deliberately simple and genuinely extendable — canned Demerzel tasks add
functions here (see README.md).
"""

from __future__ import annotations

import re
import unicodedata

_SLUG_STRIP_RE = re.compile(r"[^\w\s-]")
_SLUG_COLLAPSE_RE = re.compile(r"[-\s]+")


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


def truncate_middle(text: str, width: int) -> str:
    """Shorten *text* to exactly *width* characters, keeping both ends.

    Text longer than *width* keeps its start and its end with "…" (one
    character) in the middle; when the kept characters are odd in number the
    start gets the extra one. Text that already fits is returned unchanged.

    >>> truncate_middle("abcdefghij", 5)
    'ab…ij'
    """
    if width < 0:
        raise ValueError("width must be non-negative")
    if len(text) <= width:
        return text
    if width == 0:
        return ""
    keep = width - 1
    head = (keep + 1) // 2
    tail = keep // 2
    return text[:head] + "…" + text[len(text) - tail :]


def word_count(text: str) -> int:
    """Count whitespace-separated words in *text*.

    >>> word_count("the quick  brown fox")
    4
    """
    return len(text.split())


def dedupe_words(text: str) -> str:
    """Drop each word that repeats the word just before it, ignoring case.

    A word is a run of non-whitespace characters. The first word of a run of
    repeats is kept as written; whitespace is otherwise preserved.

    >>> dedupe_words("The the cat")
    'The cat'
    """
    parts = re.split(r"(\s+)", text)
    out = [parts[0]]
    prev = parts[0].casefold()
    for sep, word in zip(parts[1::2], parts[2::2]):
        key = word.casefold()
        if word and key == prev:
            continue
        out.append(sep)
        out.append(word)
        if word:
            prev = key
    return "".join(out)
