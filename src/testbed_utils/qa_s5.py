"""Shouting helper for the QA-20261230-S5 story."""

from __future__ import annotations


def shout(text: str) -> str:
    """Return ``text`` in upper case with one ``!`` appended.

    >>> shout("hello")
    'HELLO!'
    """
    return text.upper() + "!"
