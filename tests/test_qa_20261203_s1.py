import os
import pathlib
import stat
import subprocess

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "qa" / "qa-20261203-s1.sh"
USAGE = "USAGE: qa-20261203-s1.sh <text>\n"


def run_script(args, cwd=None):
    result = subprocess.run(
        [str(SCRIPT), *args], capture_output=True, text=True, timeout=10, cwd=cwd
    )
    return result.returncode, result.stdout, result.stderr


class TestUpperCase:
    def test_lower_case_word(self):
        assert run_script(["hello"]) == (0, "HELLO\n", "")

    def test_mixed_text(self):
        assert run_script(["Hello, World 42!"]) == (0, "HELLO, WORLD 42!\n", "")

    def test_already_upper_case(self):
        assert run_script(["ABC"]) == (0, "ABC\n", "")

    def test_only_first_argument_used(self):
        assert run_script(["abc", "def"]) == (0, "ABC\n", "")

    def test_option_like_argument_printed_literally(self):
        assert run_script(["-n"]) == (0, "-N\n", "")

    def test_backslash_kept(self):
        assert run_script(["a\\tb"]) == (0, "A\\TB\n", "")

    def test_empty_argument_prints_empty_line(self):
        assert run_script([""]) == (0, "\n", "")

    def test_from_another_directory(self, tmp_path):
        assert run_script(["hello"], cwd=tmp_path) == (0, "HELLO\n", "")


class TestNoArgument:
    def test_prints_usage_and_exits_2(self):
        assert run_script([]) == (2, USAGE, "")


class TestScriptShape:
    def test_shebang(self):
        assert SCRIPT.read_bytes().startswith(b"#!/usr/bin/env bash\n")

    def test_executable(self):
        assert os.stat(SCRIPT).st_mode & stat.S_IXUSR

    def test_lf_line_endings(self):
        assert b"\r" not in SCRIPT.read_bytes()
