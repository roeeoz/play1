from testbed_utils.stop_slug_native import stop_slug_native


def test_stop_slug_native():
    assert stop_slug_native("  Hello   Big World ") == "hello-big-world"
