from testbed_utils.farewell import farewell, wave


def test_farewell():
    assert farewell("Ada") == "Goodbye, Ada."


def test_wave():
    assert wave("Ada") == "BYE, ADA!"


def test_wave_upper_cases_lowercase_name():
    assert wave("bob") == "BYE, BOB!"


def test_farewell_defaults_to_friend():
    assert farewell() == "Goodbye, friend."
