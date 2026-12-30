"""Word-slug helper for QA-20261230-S4-B."""

from __future__ import annotations


def slug_words(text: str) -> str:
    """Lower-case *text* and join its words with hyphens.

    Words are separated by whitespace, underscores or hyphens, so the
    result never has repeated hyphens or a hyphen at either end.

    Raises TypeError when *text* is not a str.
    """
    if not isinstance(text, str):
        raise TypeError(
            f"slug_words() expects text to be a str, not {type(text).__name__}"
        )
    return "-".join(text.lower().replace("_", " ").replace("-", " ").split())
