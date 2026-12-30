from testbed_utils.qa_s5y import whisper


def test_lowercases_and_appends_ellipsis():
    assert whisper("Hello World") == "hello world..."


def test_empty_text_gives_only_ellipsis():
    assert whisper("") == "..."


def test_already_lower_case():
    assert whisper("quiet") == "quiet..."


def test_caseless_characters_are_kept():
    assert whisper("ABC 123!") == "abc 123!..."


def test_is_the_textutils_function():
    from testbed_utils import textutils

    assert whisper is textutils.whisper
