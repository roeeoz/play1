import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "onepod_hello.py"


def test_onepod_hello_prints_one_pod():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=10, cwd=REPO_ROOT,
    )
    assert result.returncode == 0
    assert result.stdout == "one pod\n"
    assert result.stderr == ""
