"""The ``tpr_slug`` helper: lower-case text joined into a hyphenated slug."""

from __future__ import annotations


def tpr_slug(text: str) -> str:
    """Lower-case *text* and join its whitespace-separated words with hyphens.

    >>> tpr_slug("Hello World")
    'hello-world'
    >>> tpr_slug("")
    ''
    """
    return "-".join(text.lower().split())
