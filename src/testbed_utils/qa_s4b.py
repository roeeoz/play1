"""Slug helper (QA S4 base version)."""


def slug_words(text: str) -> str:
    """Join the words of a text with hyphens, upper-cased."""
    return "-".join(text.upper().split())
