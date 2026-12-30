import doctest

import pytest

from testbed_utils import qa_s3
from testbed_utils.qa_s3 import make_slug


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hello, World!", "hello-world"),
        ("  --Hi--  ", "hi"),
        ("Salt & Pepper", "salt-and-pepper"),
        ("A&B", "a-and-b"),
        ("&", "and"),
        ("!!!", "untitled"),
        ("", "untitled"),
        ("abcdefghijklmnopqrstuvwxyz", "abcdefghijklmnopqrst"),
        ("The quick brown fox jumps over the lazy dog", "the-quick-brown-fox"),
    ],
)
def test_make_slug(text, expected):
    assert make_slug(text) == expected


def test_doctests_pass():
    results = doctest.testmod(qa_s3)
    assert results.attempted > 0
    assert results.failed == 0
