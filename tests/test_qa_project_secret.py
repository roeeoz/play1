import os


def test_project_secret_reaches_the_suite():
    """Needs the project secret QA_SUITE_PASS (Settings -> Environment)."""
    assert os.environ.get("QA_SUITE_PASS"), "QA_SUITE_PASS is not set"
