# Checks the alpha note.
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ALPHA = REPO_ROOT / "qa" / "20261223b-s4" / "alpha.txt"


def test_alpha_file_exists():
    assert ALPHA.is_file()


def test_alpha_text():
    assert ALPHA.read_text(encoding="utf-8").splitlines() == ["alpha one"]
