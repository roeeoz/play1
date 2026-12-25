from testbed_utils.greeting_formats import salute, shout


class TestSalute:
    def test_salute(self):
        assert salute("Ada") == "Good day, Ada."

    def test_salute_keeps_case(self):
        assert salute("ada") == "Good day, ada."

    def test_salute_defaults_to_friend(self):
        assert salute() == "Good day, friend."


class TestShout:
    def test_shout(self):
        assert shout("Ada") == "HELLO, ADA!"

    def test_shout_upper_cases_whole_name(self):
        assert shout("ada lovelace") == "HELLO, ADA LOVELACE!"
