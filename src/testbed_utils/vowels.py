"""Vowel-counting helper."""

from __future__ import annotations

_VOWELS = frozenset("aeiouAEIOU")


def count_vowels(text: str) -> int:
    """Return how many of the letters a, e, i, o, u (any case) *text* has.

    >>> count_vowels("Hello World")
    3
    """
    return sum(1 for ch in text if ch in _VOWELS)
