"""QA-20261230-S5 Y: ``whisper``, a quiet version of a text."""

from __future__ import annotations


def whisper(text: str) -> str:
    """Return ``text`` in lower case followed by ``...``; an empty text gives ``...``.

    >>> whisper("Hi")
    'hi...'
    """
    return text.lower() + "..."
