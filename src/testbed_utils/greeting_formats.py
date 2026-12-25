"""Two greeting formats: a polite salute and an upper-cased shout."""

from __future__ import annotations


def salute(name: str = "friend") -> str:
    """Return a polite greeting for ``name``, used as given.

    Called without a name, it greets ``friend``.

    >>> salute("Ada")
    'Good day, Ada.'
    >>> salute()
    'Good day, friend.'
    """
    return f"Good day, {name}."


def shout(name: str) -> str:
    """Return a shouted greeting with ``name`` upper-cased.

    >>> shout("Ada")
    'HELLO, ADA!'
    """
    return f"HELLO, {name.upper()}!"
