from testbed_utils.stop_slug_claude import stop_slug_claude


def test_stop_slug_claude_lowercases_and_hyphenates_words():
    assert stop_slug_claude("  Hello   Big\tWorld ") == "hello-big-world"
