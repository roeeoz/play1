"""Native slug helper: lower-case text and join its words with hyphens."""

from __future__ import annotations


def stop_slug_native(text: str) -> str:
    """Lower-case *text* and join its whitespace-separated words with hyphens.

    >>> stop_slug_native("Hello Big World")
    'hello-big-world'
    """
    return "-".join(text.lower().split())


def backwards_native(text: str) -> str:
    """Return *text* reversed."""
    return text[::-1]


def whisper_native(text: str) -> str:
    """Return *text* lower-cased."""
    return text.lower()
