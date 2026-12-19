from testbed_utils.tpr_slug import tpr_slug


def test_two_words():
    assert tpr_slug("Hello World") == "hello-world"


def test_single_word():
    assert tpr_slug("Hello") == "hello"


def test_collapses_mixed_whitespace():
    assert tpr_slug("  A \t b\n  C  ") == "a-b-c"


def test_keeps_punctuation():
    assert tpr_slug("Hello, World!") == "hello,-world!"


def test_empty_string():
    assert tpr_slug("") == ""
