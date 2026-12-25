from testbed_utils.greeting import greet


def test_greet():
    assert greet("Ada") == "Hello, Ada!"


def test_greet_defaults_to_world():
    assert greet() == "Hello, world!"
