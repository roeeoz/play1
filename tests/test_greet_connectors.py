import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "tools" / "greet_connectors.py"


def test_prints_he_il_greeting():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)], capture_output=True, text=True
    )
    assert result.returncode == 0
    assert result.stdout == "Shalom Halo 7391\n"
    assert result.stderr == ""
