from testbed_utils.qa_s5z import murmur


class TestMurmur:
    def test_lower_cases_and_wraps_in_asterisks(self):
        assert murmur("Hi") == "*hi*"

    def test_mixed_case_and_spaces(self):
        assert murmur("Hello World") == "*hello world*"

    def test_empty_string(self):
        assert murmur("") == "**"

    def test_already_lower_case_is_only_wrapped(self):
        assert murmur("quiet") == "*quiet*"

    def test_adds_exactly_one_asterisk_on_each_side(self):
        assert murmur("*a*") == "**a**"

    def test_digits_are_kept(self):
        assert murmur("ABC123") == "*abc123*"
