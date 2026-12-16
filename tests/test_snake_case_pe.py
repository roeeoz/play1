from testbed_utils.snake_case_pe import snake_case_pe


def test_lowercases_and_joins_words():
    assert snake_case_pe("Hello World") == "hello_world"


def test_single_word():
    assert snake_case_pe("Hello") == "hello"


def test_empty_string():
    assert snake_case_pe("") == ""


def test_hyphens_separate_words():
    assert snake_case_pe("Foo-Bar baz") == "foo_bar_baz"


def test_dots_separate_words():
    assert snake_case_pe("Foo.Bar baz") == "foo_bar_baz"
