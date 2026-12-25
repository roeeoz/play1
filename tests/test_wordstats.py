from testbed_utils.wordstats import word_counts


class TestWordCounts:
    def test_case_is_ignored(self):
        assert word_counts("The the") == {"the": 2}

    def test_punctuation_around_words_is_stripped(self):
        assert word_counts("Hello, world! Hello.") == {"hello": 2, "world": 1}

    def test_quotes_around_a_word_are_stripped(self):
        assert word_counts("'quoted'") == {"quoted": 1}

    def test_apostrophe_inside_a_word_is_kept(self):
        assert word_counts("Don't stop, don't") == {"don't": 2, "stop": 1}

    def test_typographic_apostrophe_inside_a_word_is_kept(self):
        assert word_counts("Don\u2019t stop, don't") == {"don't": 2, "stop": 1}

    def test_closing_quote_after_a_word_is_stripped(self):
        assert word_counts("\u2018yes\u2019 'no'") == {"no": 1, "yes": 1}

    def test_combining_marks_stay_in_the_word(self):
        assert len(word_counts("\u0130stanbul")) == 1

    def test_decomposed_text_counts_with_composed(self):
        nfd = "re\u0301sume\u0301"
        assert word_counts(f"{nfd} r\u00e9sum\u00e9") == {"r\u00e9sum\u00e9": 2}

    def test_hebrew_niqqud_stays_in_the_word(self):
        assert len(word_counts("\u05e9\u05c1\u05b8\u05dc\u05d5\u05b9\u05dd")) == 1

    def test_zero_width_non_joiner_stays_in_the_word(self):
        assert word_counts("\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645 \u06a9\u062a\u0627\u0628\u200c\u0647\u0627") == {
            "\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645": 1,
            "\u06a9\u062a\u0627\u0628\u200c\u0647\u0627": 1,
        }

    def test_soft_hyphen_is_dropped_and_joins_the_word(self):
        assert word_counts("infor\u00admation information") == {"information": 2}

    def test_zero_width_space_separates_words(self):
        assert word_counts("one\u200btwo one") == {"one": 2, "two": 1}

    def test_zero_width_joiner_stays_in_the_word(self):
        assert word_counts("a\u200db") == {"a\u200db": 1}

    def test_trailing_format_character_is_not_part_of_the_word(self):
        assert word_counts("word\u200c word") == {"word": 2}

    def test_ordered_by_frequency_then_alphabetically(self):
        result = word_counts("d c a b a b a")
        assert list(result.items()) == [("a", 3), ("b", 2), ("c", 1), ("d", 1)]

    def test_ties_ignore_accents(self):
        assert list(word_counts("zebra éclair")) == ["éclair", "zebra"]

    def test_empty_text(self):
        assert word_counts("") == {}

    def test_only_punctuation_and_whitespace(self):
        assert word_counts("  ... ,!? ' \n") == {}
