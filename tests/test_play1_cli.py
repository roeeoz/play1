import io
import shutil
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import pytest

import testbed_utils
from testbed_utils.play1_cli import USAGE, main

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_VERSION = version("testbed-utils")


def run_main(args, prog="play1"):
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    exit_code = 0
    with patch("sys.argv", [prog] + args):
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            try:
                main()
            except SystemExit as exc:
                exit_code = exc.code if exc.code is not None else 0
    return exit_code, stdout_buf.getvalue(), stderr_buf.getvalue()


class TestVersion:
    def test_prints_version_line(self):
        exit_code, stdout, stderr = run_main(["--version"])
        assert exit_code == 0
        assert stdout == f"play1 {DIST_VERSION}\n"
        assert stderr == ""

    def test_name_is_play1_whatever_the_program_name(self):
        exit_code, stdout, stderr = run_main(["--version"], prog="/usr/bin/Other")
        assert exit_code == 0
        assert stdout == f"play1 {DIST_VERSION}\n"
        assert stderr == ""


class TestUsage:
    @pytest.mark.parametrize("args", [[], ["--help"], ["-h"]])
    def test_usage_line(self, args):
        exit_code, stdout, stderr = run_main(args)
        assert exit_code == 0
        assert stdout == "usage: play1 [--version]\n"
        assert USAGE == "usage: play1 [--version]"
        assert stderr == ""


class TestRefused:
    @pytest.mark.parametrize(
        "args",
        [
            ["--foo"],
            ["extra"],
            ["-V"],
            ["--vers"],
            ["--version=x"],
            ["--version", "extra"],
            ["--version", "--version"],
            ["--help", "extra"],
            [""],
        ],
    )
    def test_unrecognized_arguments(self, args):
        exit_code, stdout, stderr = run_main(args)
        assert exit_code == 2
        assert stdout == ""
        assert stderr == f"play1: error: unrecognized arguments: {' '.join(args)}\n"


class TestSingleVersionSource:
    def test_dunder_version_matches_metadata_and_cli(self):
        assert isinstance(testbed_utils.__version__, str)
        assert testbed_utils.__version__ == DIST_VERSION
        _, stdout, _ = run_main(["--version"])
        assert stdout == f"play1 {testbed_utils.__version__}\n"

    def test_version_written_only_in_pyproject(self):
        assert 'version = "0.1.0"' in (REPO_ROOT / "pyproject.toml").read_text()
        for path in (REPO_ROOT / "src").rglob("*"):
            if path.is_file() and path.suffix == ".py":
                assert "0.1.0" not in path.read_text(), path

    def test_fallback_when_not_installed(self):
        code = (
            "import importlib.metadata as m\n"
            "def missing(name):\n"
            "    raise m.PackageNotFoundError(name)\n"
            "m.version = missing\n"
            "import testbed_utils\n"
            "print(testbed_utils.__version__)\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout == "0+unknown\n"


class TestInstalledScript:
    def test_console_script_prints_version(self):
        script = shutil.which("play1")
        if script is None:
            candidate = Path(sys.executable).parent / "play1"
            script = str(candidate) if candidate.exists() else None
        assert script is not None, "play1 console script not found"
        result = subprocess.run(
            [script, "--version"], capture_output=True, text=True
        )
        assert result.returncode == 0
        assert result.stdout == "play1 0.1.0\n"
        assert result.stderr == ""
