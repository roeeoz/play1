from testbed_utils.vowels import count_vowels


def test_count_vowels_mixed_case_including_y():
    assert count_vowels("Hello WORLD, AEIOU xyz") == 9
    assert count_vowels("yY") == 2
    assert count_vowels("") == 0
    assert count_vowels("xz") == 0
