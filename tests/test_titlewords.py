from testbed_utils.titlewords import title_words


def test_title_words():
    assert title_words("hello (big)  2nd world") == "Hello (Big)  2Nd World"
    assert title_words("mcDonald don't 42") == "McDonald Don't 42"
    assert title_words("") == ""
    assert title_words("a b") == "A B"
    assert title_words("x") == "X"
