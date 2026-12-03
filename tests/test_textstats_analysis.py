"""Unit tests for textstats.analysis and textstats.stopwords."""

import pytest

from textstats import analysis
from textstats.stopwords import ENGLISH_STOP_WORDS


def test_tokenize_words_keeps_apostrophes_and_normalises_curly_ones():
    assert analysis.tokenize_words("Don't stop, writer’s block!") == [
        "Don't",
        "stop",
        "writer's",
        "block",
    ]


def test_tokenize_words_splits_hyphens_and_skips_digits_and_underscores():
    assert analysis.tokenize_words("well-known 42 items_here 3rd") == [
        "well",
        "known",
        "items",
        "here",
        "rd",
    ]


def test_tokenize_words_accepts_unicode_letters():
    assert analysis.tokenize_words("Café naïve résumé") == ["Café", "naïve", "résumé"]


def test_tokenize_words_empty_text():
    assert analysis.tokenize_words("") == []


def test_split_sentences_on_terminal_punctuation():
    assert analysis.split_sentences("One. Two! Three? Four...") == [
        "One",
        "Two",
        "Three",
        "Four",
    ]


def test_split_sentences_without_final_punctuation_is_one_sentence():
    assert analysis.split_sentences("no ending here") == ["no ending here"]


def test_split_sentences_ignores_segments_without_words():
    assert analysis.split_sentences("3.14 is pi.") == ["14 is pi"]
    assert analysis.split_sentences("Wait... what?!") == ["Wait", "what"]


def test_split_sentences_empty_text():
    assert analysis.split_sentences("") == []
    assert analysis.split_sentences("...!?") == []


def test_word_count():
    assert analysis.word_count("It's a well-known fact, 42 times.") == 6
    assert analysis.word_count("") == 0


def test_sentence_count():
    assert analysis.sentence_count("Hi. How are you? Fine!") == 3
    assert analysis.sentence_count("") == 0


def test_average_sentence_length():
    assert analysis.average_sentence_length(15, 4) == pytest.approx(3.75)


@pytest.mark.parametrize("sentences", [0, -1])
def test_average_sentence_length_rejects_non_positive_sentences(sentences):
    with pytest.raises(ValueError):
        analysis.average_sentence_length(10, sentences)


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("the", 1),
        ("make", 1),
        ("fire", 1),
        ("cat", 1),
        ("table", 2),
        ("syllable", 3),
        ("readability", 5),
        ("rhythm", 1),
        ("I", 1),
        ("Don't", 1),
        ("résumé", 2),
        ("be", 1),
    ],
)
def test_count_syllables(word, expected):
    assert analysis.count_syllables(word) == expected


def test_total_syllables():
    assert analysis.total_syllables(["the", "table", "readability"]) == 8
    assert analysis.total_syllables([]) == 0


def test_polysyllable_count():
    assert analysis.polysyllable_count(["cat", "table", "syllable", "readability"]) == 2
    assert analysis.polysyllable_count([]) == 0


def test_top_words_is_case_insensitive_and_drops_stop_words():
    words = analysis.tokenize_words("The Draft and the draft. DRAFT is it; Edit it.")
    assert analysis.top_words(words) == [("draft", 3), ("edit", 1)]


def test_top_words_breaks_ties_alphabetically():
    assert analysis.top_words(["pear", "apple", "pear", "fig", "apple", "kiwi"]) == [
        ("apple", 2),
        ("pear", 2),
        ("fig", 1),
        ("kiwi", 1),
    ]


def test_top_words_limits_to_ten():
    words = analysis.tokenize_words(" ".join(f"w{c}x" for c in "abcdefghijkl") + " wlx")
    result = analysis.top_words(words)
    assert len(result) == analysis.TOP_WORDS == 10
    assert result[0] == ("wlx", 2)
    assert result[1:] == [(f"w{c}x", 1) for c in "abcdefghi"]


def test_top_words_empty_when_only_stop_words():
    assert analysis.top_words(["The", "and", "it", "Is"]) == []
    assert analysis.top_words([]) == []


def test_stop_words_are_lowercase_and_include_common_words():
    assert all(word == word.lower() for word in ENGLISH_STOP_WORDS)
    assert {"the", "and", "don't"} <= ENGLISH_STOP_WORDS
    assert not any("’" in word for word in ENGLISH_STOP_WORDS)
