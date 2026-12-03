"""Unit tests for textstats.readability (hand-computed expected values)."""

import math

import pytest

from textstats import readability


def test_flesch_reading_ease():
    # 206.835 - 1.015 * 20 - 84.6 * 1.5
    assert readability.flesch_reading_ease(100, 5, 150) == pytest.approx(59.635)


def test_flesch_kincaid_grade():
    # 0.39 * 20 + 11.8 * 1.5 - 15.59
    assert readability.flesch_kincaid_grade(100, 5, 150) == pytest.approx(9.91)


def test_gunning_fog():
    # 0.4 * (20 + 100 * 0.1)
    assert readability.gunning_fog(100, 5, 10) == pytest.approx(12.0)


def test_smog_index():
    expected = 1.0430 * math.sqrt(30) + 3.1291
    assert readability.smog_index(30, 30) == pytest.approx(expected)
    assert readability.smog_index(30, 30) == pytest.approx(8.841846, abs=1e-6)


def test_smog_index_with_no_polysyllables_is_the_constant():
    assert readability.smog_index(4, 0) == pytest.approx(3.1291)


@pytest.mark.parametrize(
    "func",
    [
        readability.flesch_reading_ease,
        readability.flesch_kincaid_grade,
        readability.gunning_fog,
    ],
)
@pytest.mark.parametrize(("words", "sentences"), [(0, 5), (100, 0), (-1, 5)])
def test_word_based_scores_reject_non_positive_counts(func, words, sentences):
    with pytest.raises(ValueError):
        func(words, sentences, 10)


@pytest.mark.parametrize("sentences", [0, -3])
def test_smog_index_rejects_non_positive_sentences(sentences):
    with pytest.raises(ValueError):
        readability.smog_index(sentences, 5)


def test_check_accepts_positive_counts_and_rejects_others():
    readability._check(1, 1)
    with pytest.raises(ValueError, match="words"):
        readability._check(0, 1)
    with pytest.raises(ValueError, match="sentences"):
        readability._check(1, 0)
