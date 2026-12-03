"""Tokenising and counting: words, sentences, syllables and common words.

This is heuristic, English-only text processing using the standard library:

- A word is a run of letters, with internal apostrophes allowed (``don't``).
  Digits and underscores are not words; hyphens split words.
- Sentences end at ``.``, ``!`` or ``?``, so abbreviations such as ``e.g.``
  or ``Dr.`` count as sentence ends.
- Syllables are counted from vowel groups, so readability scores built on
  them approximate those of published calculators.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

from textstats.stopwords import ENGLISH_STOP_WORDS

WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
SENTENCE_END_RE = re.compile(r"[.!?]+")
VOWEL_GROUP_RE = re.compile(r"[aeiouy]+")
CONSONANT_LE_RE = re.compile(r"[^aeiouy]le$")
TOP_WORDS = 10
POLYSYLLABLE_MIN = 3


def tokenize_words(text: str) -> list[str]:
    """Return the words of *text* in order, case preserved, ``’`` normalised to ``'``."""
    return [word.replace("’", "'") for word in WORD_RE.findall(text)]


def split_sentences(text: str) -> list[str]:
    """Split *text* at ``.``/``!``/``?`` and return the stripped segments holding a word."""
    segments = (segment.strip() for segment in SENTENCE_END_RE.split(text))
    return [segment for segment in segments if WORD_RE.search(segment)]


def word_count(text: str) -> int:
    """Number of words in *text*."""
    return len(tokenize_words(text))


def sentence_count(text: str) -> int:
    """Number of sentences in *text* (text with words but no final punctuation is one)."""
    return len(split_sentences(text))


def average_sentence_length(words: int, sentences: int) -> float:
    """Average sentence length in words per sentence."""
    if sentences <= 0:
        raise ValueError("sentences must be positive")
    return words / sentences


def count_syllables(word: str) -> int:
    """Estimate the syllables in an English *word* (always at least 1)."""
    ascii_word = (
        unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode("ascii")
    )
    letters = "".join(ch for ch in ascii_word.lower() if "a" <= ch <= "z")
    count = len(VOWEL_GROUP_RE.findall(letters))
    if letters.endswith("e") and count > 1 and not CONSONANT_LE_RE.search(letters):
        count -= 1  # silent final e: "make", "fire"
    return max(count, 1)


def total_syllables(words: list[str]) -> int:
    """Total estimated syllables across *words*."""
    return sum(count_syllables(word) for word in words)


def polysyllable_count(words: list[str]) -> int:
    """Number of *words* with three or more syllables."""
    return sum(1 for word in words if count_syllables(word) >= POLYSYLLABLE_MIN)


def top_words(words: list[str]) -> list[tuple[str, int]]:
    """The ten most common non-stop words, lowercased, as ``(word, count)``.

    Ordered by count, highest first, ties broken alphabetically.
    """
    counts = Counter(
        lowered
        for lowered in (word.lower() for word in words)
        if lowered not in ENGLISH_STOP_WORDS
    )
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:TOP_WORDS]
