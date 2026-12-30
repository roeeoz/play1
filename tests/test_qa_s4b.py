import pytest

from testbed_utils.qa_s4b import slug_words


def test_basic():
    assert slug_words("Hello World") == "hello-world"


def test_mixed_case():
    assert slug_words("HeLLo WoRLD") == "hello-world"


def test_whitespace_runs_and_ends():
    assert slug_words("  a \t b\n c  ") == "a-b-c"


def test_single_word():
    assert slug_words("Word") == "word"


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_or_blank(text):
    assert slug_words(text) == ""


def test_punctuation_kept():
    assert slug_words("Hello, World!") == "hello,-world!"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Snake_Case_Name", "snake-case-name"),
        ("a__b _c", "a-b-c"),
        ("_x_", "x"),
        ("__", ""),
    ],
)
def test_underscores_separate_words(text, expected):
    assert slug_words(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("-Hello World-", "hello-world"),
        ("--x--", "x"),
        ("- x -", "x"),
        ("-", ""),
    ],
)
def test_hyphens_at_ends_removed(text, expected):
    assert slug_words(text) == expected


@pytest.mark.parametrize("text", ["a-b", "a - b", "a--b", "a_-_b"])
def test_hyphens_separate_words_and_collapse(text):
    assert slug_words(text) == "a-b"


@pytest.mark.parametrize("value", [None, 42, b"Hello World", ["Hello", "World"]])
def test_non_str_raises_type_error(value):
    with pytest.raises(TypeError, match=r"slug_words\(\) expects text to be a str, not "):
        slug_words(value)


def test_hebrew_text():
    assert slug_words("שלום עולם") == "שלום-עולם"


def test_single_letter():
    assert slug_words("A") == "a"


def test_non_ascii_dashes_are_not_separators():
    # Only ASCII "-" (and "_") separate words; other dashes stay in a word.
    assert slug_words("a – b") == "a-–-b"
    assert slug_words("–x—") == "–x—"
