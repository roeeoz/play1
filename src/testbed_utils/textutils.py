"""Small text helpers.

Deliberately simple and genuinely extendable — canned Demerzel tasks add
functions here (see README.md).
"""

from __future__ import annotations

import re
import unicodedata

_SLUG_STRIP_RE = re.compile(r"[^\w\s-]")
_SLUG_COLLAPSE_RE = re.compile(r"[-\s]+")
_VOWELS = frozenset("aeiouAEIOU")
_WORD_START_RE = re.compile(r"(?<!\S)\S")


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


def is_palindrome(value: str) -> bool:
    """Return True if *value* reads the same backwards, ignoring case and
    any character that is not a letter or a digit. Letters and digits both
    count: digits are kept and compared like letters. The empty string is a
    palindrome.

    >>> is_palindrome("A man, a plan, a canal: Panama")
    True
    """
    kept = "".join(c for c in value if c.isalpha() or c.isdigit())
    # Reverse before folding: one letter can fold to several code points
    # ("İ" -> "i" + combining dot), which must not be reversed themselves.
    return kept.casefold() == kept[::-1].casefold()


def count_vowels(text: str) -> int:
    """Count the vowels a, e, i, o and u in *text*, in either case.

    >>> count_vowels("Hello World")
    3
    """
    return sum(1 for ch in text if ch in _VOWELS)


def title_case(text: str) -> str:
    """Upper-case the first character of each whitespace-separated word.

    The rest of each word, and all whitespace, is left unchanged.

    >>> title_case("hello wORLD  foo")
    'Hello WORLD  Foo'
    """
    return _WORD_START_RE.sub(lambda m: m.group().upper(), text)


def count_digits(text: str) -> int:
    """Count the ASCII digit characters ``0``-``9`` in *text*.

    >>> count_digits("a1b22c333")
    6
    """
    return sum(1 for ch in text if "0" <= ch <= "9")
