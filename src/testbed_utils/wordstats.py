"""Word frequency statistics for a text."""

from __future__ import annotations

import unicodedata
from collections import Counter
from collections.abc import Iterator

# The ASCII apostrophe and the typographic one (U+2019) both join the parts
# of one word; the typographic one is counted as the ASCII one.
_APOSTROPHES = frozenset("'’")

# Invisible characters that sit inside a word: ZERO WIDTH NON-JOINER,
# ZERO WIDTH JOINER and SOFT HYPHEN. Other format characters, such as
# ZERO WIDTH SPACE (U+200B), separate words.
_INVISIBLE_JOINERS = frozenset("\u200c\u200d\u00ad")


def _is_letter(ch: str) -> bool:
    """Return True for a letter or digit (``_`` is not one)."""
    return ch.isalnum()


def _is_mark(ch: str) -> bool:
    """Return True for a combining mark (accents, niqqud, vowel signs)."""
    return unicodedata.category(ch).startswith("M")


def _words(text: str) -> Iterator[str]:
    """Yield the words of *text*.

    A word starts with a letter or digit and goes on over letters, digits and
    combining marks. An apostrophe or one of the invisible characters ZWNJ,
    ZWJ and soft hyphen with a letter or digit on both sides is part of the
    word (``don't``); punctuation around a word is not. Soft hyphens are
    dropped from the word, since they are invisible; ZWNJ and ZWJ are kept,
    since they change how a word is spelled (Persian).
    """
    i, n = 0, len(text)
    while i < n:
        if not _is_letter(text[i]):
            i += 1
            continue
        start = i
        while i < n:
            ch = text[i]
            if _is_letter(ch) or _is_mark(ch):
                i += 1
            elif (ch in _APOSTROPHES or ch in _INVISIBLE_JOINERS) and i + 1 < n and _is_letter(text[i + 1]):
                i += 1
            else:
                break
        yield text[start:i].replace("’", "'").replace("\u00ad", "")


def _alpha_key(word: str) -> str:
    """Return *word* with its accents removed, for alphabetical ordering."""
    decomposed = unicodedata.normalize("NFKD", word)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def word_counts(text: str) -> dict[str, int]:
    """Count how often each word occurs in *text*, ignoring case.

    The result runs from the most frequent word to the least; words that tie
    are in alphabetical order.

    >>> word_counts("The cat saw the dog.")
    {'the': 2, 'cat': 1, 'dog': 1, 'saw': 1}
    """
    counts = Counter(_words(unicodedata.normalize("NFC", text.lower())))
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], _alpha_key(kv[0]), kv[0])))
