from testbed_utils.qa_s5 import shout


class TestShout:
    def test_upper_cases_and_appends_bang(self):
        assert shout("hello") == "HELLO!"

    def test_mixed_case_and_spaces(self):
        assert shout("Hello World") == "HELLO WORLD!"

    def test_empty_string(self):
        assert shout("") == "!"

    def test_always_appends_exactly_one_bang(self):
        assert shout("hi!") == "HI!!"

    def test_digits_are_kept(self):
        assert shout("abc123") == "ABC123!"
