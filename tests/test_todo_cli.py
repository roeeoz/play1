import json
import subprocess
import sys

import pytest

from todo.cli import _DESCRIPTION, main


@pytest.fixture(autouse=True)
def in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def run(capsys):
    def _run(*args):
        try:
            code = main(list(args))
        except SystemExit as exc:
            code = exc.code if exc.code is not None else 0
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return _run


def test_full_flow(run, tmp_path):
    assert run("add", "Buy milk", "--due", "2026-12-05") == (
        0, "Added 1: Buy milk (due 2026-12-05)\n", ""
    )
    assert run("add", "Call Ada") == (0, "Added 2: Call Ada\n", "")
    assert run("list") == (
        0, "[ ] 1  Buy milk  (due 2026-12-05)\n[ ] 2  Call Ada\n", ""
    )
    assert run("done", "1") == (0, "Done 1: Buy milk\n", "")
    assert run("done", "1") == (0, "Already done 1: Buy milk\n", "")
    assert run("list") == (
        0, "[x] 1  Buy milk  (due 2026-12-05)\n[ ] 2  Call Ada\n", ""
    )
    assert run("remove", "1") == (0, "Removed 1: Buy milk\n", "")
    assert run("list") == (0, "[ ] 2  Call Ada\n", "")
    assert json.loads((tmp_path / "todo.json").read_text(encoding="utf-8")) == [
        {"id": 2, "title": "Call Ada", "done": False, "due": None}
    ]


def test_list_without_file(run, tmp_path):
    assert run("list") == (0, "No items.\n", "")
    assert not (tmp_path / "todo.json").exists()


class TestJson:
    def test_add(self, run):
        code, out, err = run("--json", "add", "Buy milk", "--due", "2026-12-05")
        assert (code, err) == (0, "")
        assert json.loads(out) == {"id": 1, "title": "Buy milk", "done": False, "due": "2026-12-05"}

    def test_list(self, run):
        code, out, _ = run("--json", "list")
        assert (code, json.loads(out)) == (0, [])
        run("add", "a")
        run("add", "b")
        code, out, _ = run("--json", "list")
        assert code == 0
        assert [item["title"] for item in json.loads(out)] == ["a", "b"]

    def test_done(self, run):
        run("add", "a")
        code, out, _ = run("--json", "done", "1")
        assert (code, json.loads(out)) == (0, {"id": 1, "title": "a", "done": True, "due": None})

    def test_remove(self, run):
        run("add", "a")
        code, out, _ = run("--json", "remove", "1")
        assert (code, json.loads(out)) == (0, {"id": 1, "title": "a", "done": False, "due": None})
        assert json.loads(run("--json", "list")[1]) == []

    def test_todo_error_is_json_on_stderr(self, run):
        code, out, err = run("--json", "done", "3")
        assert (code, out) == (2, "")
        assert json.loads(err) == {"error": "no item with id 3"}


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["frobnicate"],
        ["add"],
        ["done"],
        ["done", "abc"],
        ["done", "0"],
        ["done", "-1"],
        ["remove", "1.5"],
        ["--bogus", "list"],
    ],
)
def test_usage_errors_exit_2(run, args):
    code, out, err = run(*args)
    assert (code, out) == (2, "")
    assert "usage:" in err and "error:" in err


@pytest.mark.parametrize(
    "args, message",
    [
        (["add", ""], "title must not be empty"),
        (["add", "   "], "title must not be empty"),
        (["add", "x", "--due", "2026-02-30"], "invalid due date '2026-02-30': expected YYYY-MM-DD"),
        (["add", "x", "--due", "tomorrow"], "invalid due date 'tomorrow': expected YYYY-MM-DD"),
        (["done", "5"], "no item with id 5"),
        (["remove", "5"], "no item with id 5"),
    ],
)
def test_todo_errors_exit_2(run, tmp_path, args, message):
    code, out, err = run(*args)
    assert (code, out, err) == (2, "", f"todo: error: {message}\n")
    assert not (tmp_path / "todo.json").exists()


def test_corrupt_file_is_not_overwritten(run, tmp_path):
    path = tmp_path / "todo.json"
    path.write_text("{oops", encoding="utf-8")
    assert run("add", "x") == (2, "", "todo: error: todo.json is not a valid to-do file\n")
    assert path.read_text(encoding="utf-8") == "{oops"
    code, out, err = run("--json", "list")
    assert (code, out) == (2, "")
    assert json.loads(err) == {"error": "todo.json is not a valid to-do file"}


def test_directory_named_todo_json(run, tmp_path):
    (tmp_path / "todo.json").mkdir()
    code, out, err = run("list")
    assert (code, out) == (2, "")
    assert err.startswith("todo: error: cannot read todo.json: ")
    assert err.count("\n") == 1


class TestHelp:
    def test_main_help(self, run):
        code, out, _ = run("--help")
        assert code == 0
        assert "usage: python -m todo" in out
        assert _DESCRIPTION in out
        assert 'python -m todo add "Buy milk" --due 2026-12-05' in out
        assert "todo.json" in out

    def test_description_fits_one_line(self):
        assert len(_DESCRIPTION) <= 76

    @pytest.mark.parametrize("command", ["add", "list", "done", "remove"])
    def test_command_help(self, run, command):
        code, out, _ = run(command, "--help")
        assert code == 0
        assert f"usage: python -m todo {command}" in out


def test_python_dash_m_entry_point():
    proc = subprocess.run(
        [sys.executable, "-m", "todo", "--help"], capture_output=True, text=True, timeout=60
    )
    assert proc.returncode == 0
    assert _DESCRIPTION in proc.stdout
