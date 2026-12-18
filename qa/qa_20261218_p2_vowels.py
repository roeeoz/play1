"""QA-20261218-P2: count the vowels in a string."""

VOWELS = frozenset("aeiou")


def count_vowels(text: str) -> int:
    """Return the number of vowels (a, e, i, o, u, case-insensitive) in *text*.

    Only those five letters count: "y" and accented letters do not, and an
    empty string has 0 vowels.
    """
    return sum(1 for ch in text if ch.lower() in VOWELS)


def test_count_vowels():
    assert count_vowels("AEIOU and xyz") == 6
    assert count_vowels("\u0130STANBUL") == 2  # "İ" lowercases to two chars
