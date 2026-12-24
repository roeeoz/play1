from testbed_utils.textutils import (
    dedupe_words,
    slugify,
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


class TestDedupeWords:
    def test_basic(self):
        assert dedupe_words("the the cat") == "the cat"

    def test_case_insensitive_keeps_first(self):
        assert dedupe_words("The THE the cat") == "The cat"

    def test_non_adjacent_repeat_kept(self):
        assert dedupe_words("a b a") == "a b a"

    def test_empty(self):
        assert dedupe_words("") == ""

    def test_no_repeats_unchanged(self):
        assert dedupe_words("a  b\n") == "a  b\n"

    def test_whitespace_preserved_around_dropped_word(self):
        assert dedupe_words("a  a b") == "a b"
        assert dedupe_words(" a a\n") == " a\n"
        assert dedupe_words("   ") == "   "
