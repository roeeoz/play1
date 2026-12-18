from qa_20261218_s2_reverse import reverse_words


def test_reverse_words_acceptance():
    assert reverse_words("a b c") == "c b a"


def test_reverse_words_single_word():
    assert reverse_words("hello") == "hello"


def test_reverse_words_empty():
    assert reverse_words("") == ""
