"""Sandbox slug helper: lower-case text and hyphen-join its words."""

from __future__ import annotations


def stop_slug_sandbox(text: str) -> str:
    """Lower-case *text* and join its words with hyphens."""
    return "-".join(text.lower().split())


def shout_sandbox(text: str) -> str:
    """Upper-case *text*."""
    return text.upper()


def whisper_sandbox(text: str) -> str:
    """Lower-case *text*."""
    return text.lower()
