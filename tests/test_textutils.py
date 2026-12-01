import re
import sys
import unicodedata

from testbed_utils.textutils import slugify, truncate, word_count

_PREV_STRIP_RE = re.compile(r"[^\w\s-]")
_PREV_COLLAPSE_RE = re.compile(r"[-\s]+")


def _previous_slugify(text: str) -> str:
    """``slugify`` before ELT-1, kept verbatim as the oracle for non-letters."""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    stripped = _PREV_STRIP_RE.sub("", ascii_text).strip().lower()
    return _PREV_COLLAPSE_RE.sub("-", stripped)


def _code_points():
    for cp in range(0x80, sys.maxunicode + 1):
        if not 0xD800 <= cp <= 0xDFFF:
            yield chr(cp)


class TestSlugify:
    def test_basic(self):
        assert slugify("Hello, World!") == "hello-world"

    def test_collapses_whitespace_and_hyphens(self):
        assert slugify("a  b --  c") == "a-b-c"

    def test_keeps_accents(self):
        assert slugify("Café au Lait") == "café-au-lait"

    def test_empty(self):
        assert slugify("") == ""

    def test_keeps_hebrew(self):
        assert slugify("שלום עולם") == "שלום-עולם"

    def test_keeps_niqqud(self):
        assert slugify("שָׁלוֹם") == "שָׁלוֹם"

    def test_keeps_other_scripts(self):
        assert slugify("Straße") == "straße"
        assert slugify("Привет мир") == "привет-мир"
        assert slugify("Ελλάδα") == "ελλάδα"

    def test_keeps_combining_vowel_signs(self):
        assert slugify("हिन्दी") == "हिन्दी"

    def test_decomposed_input_matches_precomposed(self):
        assert slugify("Cafe\u0301") == "caf\u00e9"

    def test_keeps_compatibility_letters(self):
        assert slugify("ﬁle") == "ﬁle"
        assert slugify("ＡＢＣ") == "ａｂｃ"

    def test_non_letters_as_before(self):
        assert slugify("Brand™") == "brandtm"
        assert slugify("x² ½ ①") == "x2-12-1"
        assert slugify("١٢٣") == ""

    def test_every_letter_is_kept(self):
        wrong = [
            c
            for c in _code_points()
            if c.isalpha() and slugify(c) != unicodedata.normalize("NFC", c).lower()
        ]
        assert wrong == []

    def test_every_other_character_unchanged(self):
        changed = [
            c
            for c in _code_points()
            if not c.isalpha()
            and not unicodedata.category(c).startswith("M")
            and slugify(c) != _previous_slugify(c)
        ]
        assert changed == []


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
