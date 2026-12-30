"""Word-slug helper for QA-20261230-S4-B."""

from __future__ import annotations


def slug_words(text: str) -> str:
    """Lower-case *text* and join its words with hyphens.

    Words are separated by whitespace, underscores or hyphens, so the
    result never has repeated hyphens or a hyphen at either end.
    """
    return "-".join(text.lower().replace("_", " ").replace("-", " ").split())
