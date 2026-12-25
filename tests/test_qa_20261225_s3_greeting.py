from testbed_utils.greeting import greet


def test_greet():
    assert greet("Ada") == "Hello, Ada!"
