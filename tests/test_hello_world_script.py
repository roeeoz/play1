"""FINL-1: checks for the hello-world/hello.sh bash script."""

import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FOLDER = REPO_ROOT / "hello-world"
SCRIPT = FOLDER / "hello.sh"


def _run():
    # Run the script directly, without a `bash` prefix, so the shebang is used.
    return subprocess.run([str(SCRIPT)], capture_output=True, check=False)


def test_runs_directly_and_exits_zero():
    result = _run()
    assert result.returncode == 0
    assert result.stderr == b""


def test_output_is_exactly_hello_world():
    assert _run().stdout == b"hello world"


def test_has_bash_shebang_and_is_executable():
    with SCRIPT.open("rb") as f:
        assert f.readline().rstrip(b"\n") == b"#!/bin/bash"
    assert os.access(SCRIPT, os.X_OK)


def test_folder_holds_only_the_script():
    assert os.listdir(FOLDER) == ["hello.sh"]
