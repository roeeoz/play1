"""Shout a URL slug in upper case (QA-20261230-S3 B)."""

from __future__ import annotations

from testbed_utils.qa_s3 import make_slug


def shout_slug(text: str) -> str:
    """Return the slug of ``text`` (see ``make_slug``) in upper case.

    >>> shout_slug("Hello World")
    'HELLO-WORLD'
    """
    return make_slug(text).upper()
