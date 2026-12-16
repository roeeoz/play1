from testbed_utils.argo_case_pe import argo_case_pe


class TestArgoCasePe:
    def test_basic(self):
        assert argo_case_pe("Hello World") == "hello_world"

    def test_single_word(self):
        assert argo_case_pe("HELLO") == "hello"

    def test_collapses_and_strips_whitespace(self):
        assert argo_case_pe("  Foo \t Bar\nBaz  ") == "foo_bar_baz"

    def test_empty(self):
        assert argo_case_pe("") == ""

    def test_single_letter(self):
        assert argo_case_pe("Q") == "q"
