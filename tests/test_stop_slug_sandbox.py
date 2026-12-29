from testbed_utils.stop_slug_sandbox import stop_slug_sandbox


def test_stop_slug_sandbox_lowercases_and_hyphenates():
    assert stop_slug_sandbox("  Hello   Big World ") == "hello-big-world"
