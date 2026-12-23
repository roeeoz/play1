# Checks the beta note.
# Checks the beta note: "beta after " followed by the alpha note's text.
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ALPHA = REPO_ROOT / "qa" / "20261223b-s4" / "alpha.txt"
BETA = REPO_ROOT / "qa" / "20261223b-s4" / "beta.txt"


def test_beta_file_exists():
    assert BETA.is_file()


def test_beta_text():
    assert BETA.read_text(encoding="utf-8") == "beta after " + ALPHA.read_text(
        encoding="utf-8"
    )
