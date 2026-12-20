from testbed_utils.textutils import (
    initials,
    reverse_text,
    shout,
    slugify,
    truncate,
    whisper,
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


class TestWordCount:
    def test_basic(self):
        assert word_count("the quick brown fox") == 4

    def test_extra_whitespace(self):
        assert word_count("  a   b  ") == 2

    def test_empty(self):
        assert word_count("") == 0


class TestShout:
    def test_basic(self):
        assert shout("hello world") == "HELLO WORLD!"


class TestWhisper:
    def test_lowercases_and_appends_dots(self):
        assert whisper("Hello WORLD") == "hello world..."


class TestReverseText:
    def test_basic(self):
        assert reverse_text("hello") == "olleh"


class TestInitials:
    def test_basic(self):
        assert initials("portable network graphics") == "PNG"

    def test_uppercases_mixed_case(self):
        assert initials("Hello wOrld") == "HW"

    def test_extra_whitespace(self):
        assert initials("  as   soon\tas\npossible  ") == "ASAP"

    def test_single_word(self):
        assert initials("python") == "P"

    def test_empty_and_whitespace_only(self):
        assert initials("") == ""
        assert initials("   ") == ""

    def test_skips_words_starting_with_digit(self):
        assert initials("top 10 tips") == "TT"
        assert initials("3rd party API") == "PA"

    def test_keeps_words_with_digits_after_first_char(self):
        assert initials("web3 apps") == "WA"

    def test_only_digit_words(self):
        assert initials("1 2 3") == ""
