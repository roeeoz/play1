"""Slug helper: lower-case text and join its words with hyphens."""


def stop_slug_claude(text: str) -> str:
    """Return ``text`` lower-cased, its whitespace-separated words joined by hyphens."""
    return "-".join(text.lower().split())


def shout_claude(text: str) -> str:
    """Return ``text`` upper-cased."""
    return text.upper()


def whisper_claude(text: str) -> str:
    """Return ``text`` lower-cased."""
    return text.lower()
