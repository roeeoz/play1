"""Readability scores, each a pure function of word, sentence and syllable counts.

Scores are returned unrounded. Counts come from :mod:`textstats.analysis`,
whose syllable counting is a heuristic, so scores approximate published ones.
"""

from __future__ import annotations

import math


def _check(words: int, sentences: int) -> None:
    if words <= 0:
        raise ValueError("words must be positive")
    if sentences <= 0:
        raise ValueError("sentences must be positive")


def flesch_reading_ease(words: int, sentences: int, syllables: int) -> float:
    """Flesch reading ease: higher is easier (roughly 0-100)."""
    _check(words, sentences)
    return 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)


def flesch_kincaid_grade(words: int, sentences: int, syllables: int) -> float:
    """Flesch-Kincaid grade level (US school grade)."""
    _check(words, sentences)
    return 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59


def gunning_fog(words: int, sentences: int, complex_words: int) -> float:
    """Gunning fog index; *complex_words* are words of three or more syllables.

    The classic exclusions (proper nouns, compounds, -es/-ed/-ing suffixes)
    are not applied.
    """
    _check(words, sentences)
    return 0.4 * ((words / sentences) + 100 * (complex_words / words))


def smog_index(sentences: int, polysyllables: int) -> float:
    """SMOG index from the polysyllable (3+ syllables) count.

    The formula is calibrated for samples of 30 or more sentences; it is
    computed for any length here, so short texts get a rougher estimate.
    """
    if sentences <= 0:
        raise ValueError("sentences must be positive")
    return 1.0430 * math.sqrt(polysyllables * 30 / sentences) + 3.1291
