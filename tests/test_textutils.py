import testbed_utils
from testbed_utils import textutils
from testbed_utils.textutils import (
    reverse_text,
    shout,
    slugify,
    swapcase,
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


class TestSwapcase:
    def test_swaps_case(self):
        assert swapcase("Hello World 123") == "hELLO wORLD 123"

    def test_exported_from_package_root(self):
        assert testbed_utils.swapcase is textutils.swapcase
        assert "swapcase" in testbed_utils.__all__


class TestReverseText:
    def test_basic(self):
        assert reverse_text("hello") == "olleh"
