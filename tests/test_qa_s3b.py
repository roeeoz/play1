import doctest

import pytest

from testbed_utils import qa_s3b
from testbed_utils.qa_s3 import make_slug
from testbed_utils.qa_s3b import shout_slug


def test_shout_slug_hello_world():
    assert shout_slug("Hello World") == "HELLO-WORLD"


@pytest.mark.parametrize(
    "text",
    [
        "Salt & Pepper",
        "!!!",
        "The quick brown fox jumps over the lazy dog",
    ],
)
def test_shout_slug_is_make_slug_upper_cased(text):
    assert shout_slug(text) == make_slug(text).upper()


def test_doctests_pass():
    results = doctest.testmod(qa_s3b)
    assert results.attempted > 0
    assert results.failed == 0
