"""Word frequency statistics for a text."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

# A word is a run of letters and digits; single ASCII apostrophes may join
# parts of one word (``don't``). Punctuation around a word is not part of it.
_WORD_RE = re.compile(r"[^\W_]+(?:'[^\W_]+)*")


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
    counts = Counter(_WORD_RE.findall(text.lower()))
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], _alpha_key(kv[0]), kv[0])))
