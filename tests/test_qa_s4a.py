import pytest

from testbed_utils.qa_s4a import title_words


class TestTitleWords:
    def test_basic(self):
        assert title_words("hello world") == "Hello World"

    def test_docstring_example(self):
        assert title_words("hello  world") == "Hello World"

    def test_collapses_and_trims_whitespace(self):
        assert title_words("  hello   big\tworld\n") == "Hello Big World"

    def test_keeps_rest_of_word(self):
        assert title_words("hELLO wORLD") == "HELLO WORLD"

    def test_apostrophe_inside_word(self):
        assert title_words("don't stop") == "Don't Stop"

    def test_word_starting_with_digit(self):
        assert title_words("1st place") == "1st Place"

    def test_word_starting_with_punctuation(self):
        assert title_words("'quoted' text") == "'quoted' Text"

    def test_non_ascii_letter(self):
        assert title_words("élan vital") == "Élan Vital"

    def test_empty(self):
        assert title_words("") == ""

    def test_whitespace_only(self):
        assert title_words("   ") == ""

    def test_already_title(self):
        assert title_words("Already Title") == "Already Title"

    def test_hyphen_inside_word(self):
        # A hyphen does not split a word: only its first character is uppercased.
        assert title_words("well-known fact") == "Well-known Fact"

    def test_word_starting_with_emoji(self):
        # An emoji has no upper case, so a word starting with one stays as it is.
        assert title_words("🎉party time") == "🎉party Time"

    def test_digit_inside_word(self):
        # A digit does not split a word: only the first character is uppercased.
        assert title_words("ab1cd ef") == "Ab1cd Ef"

    def test_hebrew_text_unchanged(self):
        # Hebrew has no letter case: the words are kept, whitespace is collapsed.
        assert title_words("שלום   עולם") == "שלום עולם"

    def test_single_letter(self):
        assert title_words("a") == "A"

    @pytest.mark.parametrize(
        ("value", "type_name"),
        [(None, "NoneType"), (42, "int"), (b"hello", "bytes"), (["hello"], "list")],
    )
    def test_non_str_raises_type_error(self, value, type_name):
        with pytest.raises(TypeError, match=rf"^title_words\(\) expects a str, got {type_name}$"):
            title_words(value)
