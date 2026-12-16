from testbed_utils.slug_case_pe import slug_case_pe


def test_basic():
    assert slug_case_pe("Hello World") == "hello_world"


def test_mixed_case_several_words():
    assert slug_case_pe("Make IT Work") == "make_it_work"


def test_whitespace_runs_tabs_newlines_and_ends():
    assert slug_case_pe("  a \t b\nc  ") == "a_b_c"


def test_single_word():
    assert slug_case_pe("Word") == "word"


def test_empty():
    assert slug_case_pe("") == ""


def test_hyphen_separates_words():
    assert slug_case_pe("Foo-Bar baz") == "foo_bar_baz"


def test_hyphen_runs_mixed_with_spaces_and_at_ends():
    assert slug_case_pe("-a--b - c-") == "a_b_c"


def test_hyphens_only():
    assert slug_case_pe("---") == ""


def test_non_ascii_dash_is_kept():
    assert slug_case_pe("A–B") == "a–b"


def test_digits_stay():
    assert slug_case_pe("A1 b2") == "a1_b2"
    assert slug_case_pe("Q") == "q"


def test_two_spaces():
    assert slug_case_pe("a  b") == "a_b"
