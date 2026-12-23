import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MOTTO_PATH = REPO_ROOT / "qa" / "20261223b-s3" / "motto.txt"


def test_motto_file_has_exactly_the_two_lines_and_ends_with_newline():
    content = MOTTO_PATH.read_text(encoding="utf-8")
    assert content.splitlines() == ["Tiny steps, every day", "Rest, then begin again"]
    assert content.endswith("\n")
