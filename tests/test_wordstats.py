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

    def test_ordered_by_frequency_then_alphabetically(self):
        result = word_counts("b a c b a d b")
        assert list(result.items()) == [("b", 3), ("a", 2), ("c", 1), ("d", 1)]

    def test_ties_ignore_accents(self):
        assert list(word_counts("zebra éclair")) == ["éclair", "zebra"]

    def test_empty_text(self):
        assert word_counts("") == {}

    def test_only_punctuation_and_whitespace(self):
        assert word_counts("  ... ,!? ' \n") == {}
