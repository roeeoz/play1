from testbed_utils.vowels import count_vowels


def test_count_vowels_mixed_case():
    assert count_vowels("Hello WORLD, AEIOU xyz") == 8
    assert count_vowels("") == 0
