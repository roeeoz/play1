"""Murmuring helper for the QA-20261230-S5 Z story."""

from __future__ import annotations


def murmur(text: str) -> str:
    """Return ``text`` in lower case between two ``*``.

    >>> murmur("Hi")
    '*hi*'
    """
    return "*" + text.lower() + "*"
