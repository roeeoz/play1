"""Farewell messages: a plain goodbye and an upper-cased wave."""

from __future__ import annotations


def farewell(name: str) -> str:
    """Return ``Goodbye, <name>.``.

    >>> farewell("Ada")
    'Goodbye, Ada.'
    """
    return f"Goodbye, {name}."


def wave(name: str) -> str:
    """Return ``BYE, <NAME>!`` with ``name`` upper-cased.

    >>> wave("Ada")
    'BYE, ADA!'
    """
    return f"BYE, {name.upper()}!"
