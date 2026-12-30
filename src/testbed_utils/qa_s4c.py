"""Vowel counting helper (QA S4-C)."""

_VOWELS = "aeiouAEIOU"


def count_vowels(text: str) -> int:
    """Return how many characters of ``text`` are one of a, e, i, o, u.

    Upper-case vowels count too. Each character is checked as it is, without
    normalising the text: ``y`` and precomposed accented letters such as
    ``"é"`` (U+00E9) are not counted, but a decomposed accented vowel such as
    ``"e\\u0301"`` counts as one vowel, for its base letter ``e``.
    """
    return sum(1 for ch in text if ch in _VOWELS)
