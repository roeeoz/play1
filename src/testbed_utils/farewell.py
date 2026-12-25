"""Farewell messages: a plain goodbye and an upper-cased wave."""

from __future__ import annotations


def farewell(name: str = "friend") -> str:
    """Return ``Goodbye, <name>.``; ``name`` defaults to ``friend``.

    >>> farewell("Ada")
    'Goodbye, Ada.'
    >>> farewell()
    'Goodbye, friend.'
    """
    return f"Goodbye, {name}."


def wave(name: str) -> str:
    """Return ``BYE, <NAME>!`` with ``name`` upper-cased.

    >>> wave("Ada")
    'BYE, ADA!'
    """
    return f"BYE, {name.upper()}!"
