import io
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from testbed_utils.wordcount import _DESCRIPTION, main


def run_main(args):
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    exit_code = 0
    with patch("sys.argv", ["testbed-wordcount"] + args):
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            try:
                main()
            except SystemExit as exc:
                exit_code = exc.code if exc.code is not None else 0
    return exit_code, stdout_buf.getvalue(), stderr_buf.getvalue()


def assert_one_error_line(text):
    assert text.startswith("Error:")
    assert text.endswith("\n")
    assert text.count("\n") == 1


def test_counts_words_across_lines_and_mixed_whitespace(tmp_path):
    path = tmp_path / "words.txt"
    path.write_text("the quick  brown\tfox\n\njumps over\n  the lazy dog\n", encoding="utf-8")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "9\n", "")


def test_empty_file_prints_zero(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "0\n", "")


def test_invalid_utf8_is_still_counted(tmp_path):
    path = tmp_path / "latin1.txt"
    path.write_bytes(b"caf\xe9 au lait\n")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "3\n", "")


def test_bom_only_file_prints_zero(tmp_path):
    path = tmp_path / "bom.txt"
    path.write_bytes(b"\xef\xbb\xbf\r\n")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "0\n", "")


def test_bom_before_text_is_not_a_word(tmp_path):
    path = tmp_path / "bom_text.txt"
    path.write_bytes(b"\xef\xbb\xbf one two\n")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "2\n", "")


def test_counts_are_summed_over_many_lines(tmp_path):
    path = tmp_path / "many.txt"
    path.write_text("a b\n" * 1000 + "last", encoding="utf-8")
    exit_code, stdout, stderr = run_main([str(path)])
    assert (exit_code, stdout, stderr) == (0, "2001\n", "")


def test_lines_option_counts_lines(tmp_path):
    path = tmp_path / "lines.txt"
    path.write_text("one two three\n\nfour\nfive six", encoding="utf-8")
    exit_code, stdout, stderr = run_main(["--lines", str(path)])
    assert (exit_code, stdout, stderr) == (0, "4\n", "")


def test_lines_option_on_empty_file_prints_zero(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    exit_code, stdout, stderr = run_main([str(path), "--lines"])
    assert (exit_code, stdout, stderr) == (0, "0\n", "")


def test_lines_option_on_missing_file_exits_2(tmp_path):
    exit_code, stdout, stderr = run_main(["--lines", str(tmp_path / "nope.txt")])
    assert exit_code == 2
    assert stdout == ""
    assert_one_error_line(stderr)


def test_missing_file_exits_2_with_one_error_line(tmp_path):
    path = tmp_path / "nope.txt"
    exit_code, stdout, stderr = run_main([str(path)])
    assert exit_code == 2
    assert stdout == ""
    assert_one_error_line(stderr)
    assert str(path) in stderr


def test_directory_exits_2_with_one_error_line(tmp_path):
    exit_code, stdout, stderr = run_main([str(tmp_path)])
    assert exit_code == 2
    assert stdout == ""
    assert_one_error_line(stderr)


def test_no_argument_is_rejected():
    exit_code, stdout, _ = run_main([])
    assert exit_code == 2
    assert stdout == ""


def test_help_shows_description(monkeypatch):
    # argparse wraps to the terminal width and may break "whitespace-separated"
    # at its hyphen, so pin a wide width; the join below absorbs other wrapping.
    monkeypatch.setenv("COLUMNS", "200")
    exit_code, stdout, _ = run_main(["--help"])
    assert exit_code == 0
    assert _DESCRIPTION in " ".join(stdout.split())
    assert len(_DESCRIPTION) <= 76
