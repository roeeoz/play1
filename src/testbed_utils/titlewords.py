"""Capitalise the first letter of every word in a text."""

from __future__ import annotations

import re

_WORD_RE = re.compile(r"\S+")


def _cap_first_letter(word: str) -> str:
    """Upper-case the first alphabetic character of *word*, leaving the rest as is."""
    for i, ch in enumerate(word):
        if ch.isalpha():
            return word[:i] + ch.upper() + word[i + 1 :]
    return word


def title_words(text: str) -> str:
    """Return *text* with the first letter of every whitespace-separated word upper-cased.

    The first letter of a word is its first alphabetic character, so
    ``"(hello"`` becomes ``"(Hello"`` and ``"2nd"`` becomes ``"2Nd"``; a word
    with no letters, such as ``"42"``, is left unchanged. Only that one letter
    changes: every other character keeps its case (unlike :meth:`str.title`).
    Whitespace is kept exactly as written, and empty *text* is returned
    unchanged.

    >>> title_words("hello (big)  2nd world")
    'Hello (Big)  2Nd World'
    """
    if not text:
        return text
    return _WORD_RE.sub(lambda m: _cap_first_letter(m.group(0)), text)
