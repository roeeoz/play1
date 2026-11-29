import os
import pathlib
import subprocess

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "qa" / "hello-world" / "hello.sh"
GREETING = "hello world\n"


def run_script(args, cwd=REPO_ROOT):
    # Run the script directly (no `bash` prefix) so the shebang and the
    # executable bit are exercised.
    result = subprocess.run(
        [str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True
    )
    return result.returncode, result.stdout, result.stderr


class TestGreeting:
    def test_prints_greeting_from_repo_root(self):
        exit_code, stdout, stderr = run_script([])
        assert exit_code == 0
        assert stdout == GREETING
        assert stderr == ""

    def test_captured_output_is_exact(self):
        _, stdout, _ = run_script([])
        # What $(...) captures: trailing newlines stripped.
        assert stdout.rstrip("\n") == "hello world"

    def test_relative_invocation_from_repo_root(self):
        result = subprocess.run(
            ["./qa/hello-world/hello.sh"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert result.stdout == GREETING
        assert result.stderr == ""

    @pytest.mark.parametrize("where", ["tmp", "root"])
    def test_same_output_from_other_directory(self, tmp_path, where):
        cwd = tmp_path if where == "tmp" else pathlib.Path("/")
        assert run_script([], cwd=cwd) == run_script([])


class TestHelp:
    def test_help(self):
        exit_code, stdout, stderr = run_script(["--help"])
        assert exit_code == 0
        assert stderr == ""
        assert stdout.endswith("\n")
        assert stdout.count("\n") == 1
        assert stdout.strip() != ""
        assert "hello world" in stdout
        assert stdout != GREETING


class TestBadArguments:
    @pytest.mark.parametrize(
        "args",
        [
            ["--bogus"],
            ["-h"],
            ["--HELP"],
            ["--help=x"],
            ["--"],
            [""],
            ["extra"],
            ["a\nb"],
            ["--help", "x"],
        ],
    )
    def test_refused(self, args):
        exit_code, stdout, stderr = run_script(args)
        assert exit_code == 2
        assert stdout == ""
        assert stderr.endswith("\n")
        assert stderr.count("\n") == 1
        assert stderr.strip() != ""
        assert len(stderr) <= 80
        # The line never echoes the argument: it is the same for every
        # refused argument list.
        _, _, reference = run_script(["--bogus"])
        assert "--bogus" not in reference
        assert stderr == reference


class TestFileProperties:
    def test_shebang(self):
        first_line = SCRIPT.read_bytes().split(b"\n", 1)[0]
        assert first_line == b"#!/bin/bash"

    def test_executable(self):
        assert os.access(SCRIPT, os.X_OK)

    def test_folder_holds_only_script(self):
        assert sorted(os.listdir(SCRIPT.parent)) == ["hello.sh"]

    def test_no_root_hello_world_folder(self):
        assert not (REPO_ROOT / "hello-world").exists()
