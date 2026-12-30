"""Turn a title into a short URL slug (QA-20261230-S3 A)."""

from __future__ import annotations

import re

_MAX_LENGTH = 20
_FALLBACK = "untitled"
_NOT_SLUG_CHARS = re.compile(r"[^a-z0-9]+")


def make_slug(text: str) -> str:
    """Return the slug of ``text``.

    ``&`` becomes the word "and", the text is lower-cased, each run of
    characters outside a-z and 0-9 becomes one dash, and dashes at either end
    are removed. The slug is cut at 20 characters, dropping a dash the cut
    leaves at the end. When nothing is left, the slug is ``"untitled"``.

    >>> make_slug("Hello, World!")
    'hello-world'
    """
    slug = _NOT_SLUG_CHARS.sub("-", text.replace("&", " and ").lower()).strip("-")
    slug = slug[:_MAX_LENGTH].rstrip("-")
    return slug or _FALLBACK
