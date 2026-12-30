"""Title-casing helper for QA-20261230-S4-A."""

from __future__ import annotations


def title_words(text: str) -> str:
    """Uppercase the first character of each word and join the words with single spaces.

    Words are runs of non-whitespace. Only the first character of each word is
    uppercased; the rest of the word is kept as it is. Leading and trailing
    whitespace is dropped. Raises ``TypeError`` when *text* is not a ``str``.

    >>> title_words("hello  world")
    'Hello World'
    >>> title_words("")
    ''
    """
    if not isinstance(text, str):
        raise TypeError(f"title_words() expects a str, got {type(text).__name__}")
    return " ".join(word[:1].upper() + word[1:] for word in text.split())
