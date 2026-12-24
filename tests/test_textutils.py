from testbed_utils.textutils import (
    count_digits,
    count_vowels,
    is_palindrome,
    slugify,
    title_case,
    truncate,
    truncate_middle,
    word_count,
)


class TestSlugify:
    def test_basic(self):
        assert slugify("Hello, World!") == "hello-world"

    def test_collapses_whitespace_and_hyphens(self):
        assert slugify("a  b --  c") == "a-b-c"

    def test_strips_accents(self):
        assert slugify("Café au Lait") == "cafe-au-lait"

    def test_empty(self):
        assert slugify("") == ""


class TestTruncate:
    def test_short_text_unchanged(self):
        assert truncate("hi", 10) == "hi"

    def test_truncates_with_suffix(self):
        assert truncate("hello world", 8) == "hello..."

    def test_exact_fit(self):
        assert truncate("hello", 5) == "hello"

    def test_tiny_limit_clips_suffix(self):
        assert truncate("hello world", 2) == ".."

    def test_negative_limit_raises(self):
        import pytest

        with pytest.raises(ValueError):
            truncate("x", -1)


class TestTruncateMiddle:
    def test_short_text_unchanged(self):
        assert truncate_middle("abc", 10) == "abc"

    def test_exact_width_unchanged(self):
        assert truncate_middle("abcde", 5) == "abcde"

    def test_odd_width(self):
        assert truncate_middle("abcdefghij", 5) == "ab…ij"

    def test_even_width_start_gets_extra_char(self):
        assert truncate_middle("abcdefghij", 6) == "abc…ij"

    def test_width_two(self):
        assert truncate_middle("abcdefghij", 2) == "a…"

    def test_width_one(self):
        assert truncate_middle("abcdefghij", 1) == "…"

    def test_width_zero(self):
        assert truncate_middle("abcdefghij", 0) == ""

    def test_result_is_exactly_width(self):
        text = "abcdefghij"
        for width in range(len(text)):
            assert len(truncate_middle(text, width)) == width

    def test_negative_width_raises(self):
        import pytest

        with pytest.raises(ValueError):
            truncate_middle("abc", -1)


class TestWordCount:
    def test_basic(self):
        assert word_count("the quick brown fox") == 4

    def test_extra_whitespace(self):
        assert word_count("  a   b  ") == 2

    def test_empty(self):
        assert word_count("") == 0


class TestIsPalindrome:
    def test_basic(self):
        assert is_palindrome("A man, a plan, a canal: Panama")
        assert is_palindrome("")
        assert is_palindrome("No 'x' in Nixon")
        assert not is_palindrome("hello")
        assert is_palindrome("12321")
        assert is_palindrome("İpİ")
        assert is_palindrome("ssß")


class TestCountVowels:
    def test_basic(self):
        assert count_vowels("HELLO world, Aeiou!") == 8

    def test_no_vowels(self):
        assert count_vowels("Rhythm: CRWTH, by 123!") == 0


class TestTitleCase:
    def test_capitalizes_first_letter_keeps_rest(self):
        assert title_case("hello wORLD  it's") == "Hello WORLD  It's"


class TestCountDigits:
    def test_basic(self):
        assert count_digits("a1b22c333") == 6
