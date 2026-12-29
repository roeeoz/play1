"""Native text helpers: a hyphen slug (`stop_slug_native`), a reverser (`backwards_native`) and a lower-caser (`whisper_native`)."""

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
