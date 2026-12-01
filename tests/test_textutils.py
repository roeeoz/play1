import re
import sys
import unicodedata

from testbed_utils.textutils import slugify, truncate, word_count


def _slugify_before_elt4(text):
    """slugify as it was before ELT-4: everything reduced to ASCII."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    stripped = re.sub(r"[^\w\s-]", "", ascii_text).strip().lower()
    return re.sub(r"[-\s]+", "-", stripped)


class TestSlugify:
    def test_basic(self):
        assert slugify("Hello, World!") == "hello-world"

    def test_collapses_whitespace_and_hyphens(self):
        assert slugify("a  b --  c") == "a-b-c"

    def test_keeps_accents(self):
        assert slugify("Café au Lait") == "café-au-lait"

    def test_empty(self):
        assert slugify("") == ""

    def test_decomposed_accents_compose(self):
        assert slugify("Cafe\u0301") == slugify("Caf\u00e9") == "caf\u00e9"

    def test_keeps_non_decomposable_latin(self):
        assert slugify("Straße") == "straße"
        assert slugify("Łódź") == "łódź"

    def test_keeps_hebrew(self):
        assert slugify("שלום עולם") == "שלום-עולם"
        assert slugify("ךםןףץ") == "ךםןףץ"

    def test_keeps_hebrew_niqqud(self):
        assert slugify("שָׁלוֹם") == unicodedata.normalize("NFC", "שָׁלוֹם")

    def test_keeps_other_scripts(self):
        assert slugify("Привет, мир!") == "привет-мир"
        assert slugify("東京 タワー") == "東京-タワー"
        assert slugify("नमस्ते") == "नमस्ते"

    def test_keeps_compatibility_letters(self):
        assert slugify("\ufb01le \uff21") == "\ufb01le-\uff41"
        assert slugify("\ufb4f") == "\ufb4f"

    def test_mixed_scripts(self):
        assert slugify("Hello שלום 2026") == "hello-שלום-2026"

    def test_non_letters_unchanged(self):
        assert slugify("x² ①") == "x2-1"
        assert slugify("\u0663") == ""
        assert slugify("Café — Bar!") == "café-bar"

    def test_every_letter_kept_as_is(self):
        failures = [
            hex(cp)
            for cp in range(0x80, sys.maxunicode + 1)
            if unicodedata.category(c := chr(cp)).startswith("L")
            and slugify(c) != unicodedata.normalize("NFC", c).lower()
        ]
        assert failures == []

    def test_non_letters_unchanged_from_before(self):
        failures = [
            hex(cp)
            for cp in range(0x80, sys.maxunicode + 1)
            if not unicodedata.category(c := chr(cp)).startswith("L")
            and slugify(c) != _slugify_before_elt4(c)
        ]
        assert failures == []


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
