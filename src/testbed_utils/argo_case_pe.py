"""argo_case_pe helper: lower-case text and join its words with underscores."""

from __future__ import annotations


def argo_case_pe(text: str) -> str:
    """Lower-case *text* and join its whitespace-separated words with underscores.

    >>> argo_case_pe("Hello World")
    'hello_world'
    """
    return "_".join(text.lower().split())
