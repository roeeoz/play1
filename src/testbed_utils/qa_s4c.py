"""Vowel counting helper (QA S4-C)."""

_VOWELS = "aeiouAEIOU"


def count_vowels(text: str) -> int:
    """Return how many characters of ``text`` are one of a, e, i, o, u.

    Upper-case vowels count too. Only these five ASCII letters are vowels:
    ``y`` and accented letters are not counted.
    """
    return sum(1 for ch in text if ch in _VOWELS)
