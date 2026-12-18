"""QA-20261218-S2: reverse the order of words in a string."""


def reverse_words(text: str) -> str:
    """Return the words of *text* in reverse order, joined by single spaces.

    >>> reverse_words("a b c")
    'c b a'
    """
    return " ".join(reversed(text.split()))
