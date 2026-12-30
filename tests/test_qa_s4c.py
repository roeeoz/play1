from testbed_utils.qa_s4c import count_vowels


def test_lower_case():
    assert count_vowels("hello world") == 3


def test_upper_and_mixed_case():
    assert count_vowels("AEIOU") == 5
    assert count_vowels("HeLLo") == 2


def test_no_vowels_and_y_is_not_a_vowel():
    assert count_vowels("rhythm") == 0


def test_empty_string():
    assert count_vowels("") == 0


def test_non_letters_ignored():
    assert count_vowels("a1!e ") == 2


def test_non_ascii_letters_not_counted():
    assert count_vowels("éü") == 0
    assert count_vowels("İ") == 0


def test_decomposed_accent_counts_its_base_vowel():
    assert count_vowels("e\u0301") == 1
