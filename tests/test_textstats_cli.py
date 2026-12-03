"""Tests for textstats.cli and the ``python -m textstats`` entry point."""

import json
import subprocess
import sys

import pytest

from textstats import cli

SAMPLE = "The cat sat. The cat ran!\n"

SAMPLE_REPORT = {
    "word_count": 6,
    "sentence_count": 2,
    "average_sentence_length": 3.0,
    "top_words": [
        {"word": "cat", "count": 2},
        {"word": "ran", "count": 1},
        {"word": "sat", "count": 1},
    ],
    "readability": {
        "flesch_reading_ease": 119.19,
        "flesch_kincaid_grade": -2.62,
        "gunning_fog": 1.2,
        "smog_index": 3.13,
    },
}

SAMPLE_TEXT_OUTPUT = """\
Words: 6
Sentences: 2
Average sentence length: 3.00 words
Flesch reading ease: 119.19
Flesch-Kincaid grade: -2.62
Gunning fog index: 1.20
SMOG index: 3.13
Most common words:
  1. cat (2)
  2. ran (1)
  3. sat (1)
"""


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "draft.txt"
    path.write_text(SAMPLE, encoding="utf-8")
    return path


# read_text


def test_read_text_returns_file_contents(sample_file):
    assert cli.read_text(str(sample_file)) == SAMPLE


def test_read_text_missing_file(tmp_path):
    path = tmp_path / "missing.txt"
    with pytest.raises(cli.TextStatsError, match="cannot read .*missing.txt"):
        cli.read_text(str(path))


def test_read_text_directory(tmp_path):
    with pytest.raises(cli.TextStatsError, match="cannot read"):
        cli.read_text(str(tmp_path))


def test_read_text_non_utf8(tmp_path):
    path = tmp_path / "latin1.txt"
    path.write_bytes(b"caf\xe9 \xff\xfe")
    with pytest.raises(cli.TextStatsError, match="not valid UTF-8 text"):
        cli.read_text(str(path))


@pytest.mark.parametrize("content", ["", "  \n\t \n"])
def test_read_text_empty_or_whitespace(tmp_path, content):
    path = tmp_path / "empty.txt"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(cli.TextStatsError, match="is empty"):
        cli.read_text(str(path))


# build_report


def test_build_report_exact():
    assert cli.build_report(SAMPLE) == SAMPLE_REPORT


def test_build_report_limits_top_words_to_ten():
    text = " ".join(f"w{c}x" for c in "abcdefghijkl") + "."
    assert len(cli.build_report(text)["top_words"]) == 10


def test_build_report_no_words_raises():
    with pytest.raises(cli.TextStatsError, match="no words"):
        cli.build_report("123 456. 7!")


# format_text


def test_format_text_exact():
    assert cli.format_text(SAMPLE_REPORT) + "\n" == SAMPLE_TEXT_OUTPUT


def test_format_text_without_top_words():
    report = dict(SAMPLE_REPORT, top_words=[])
    assert cli.format_text(report).endswith("SMOG index: 3.13\nMost common words: (none)")


# main


def test_main_prints_text_report(sample_file, capsys):
    assert cli.main([str(sample_file)]) == 0
    captured = capsys.readouterr()
    assert captured.out == SAMPLE_TEXT_OUTPUT
    assert captured.err == ""


def test_main_json_matches_build_report(sample_file, capsys):
    assert cli.main(["--json", str(sample_file)]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out) == cli.build_report(SAMPLE)
    assert captured.err == ""


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("empty.txt", b"", "is empty"),
        ("latin1.txt", b"caf\xe9", "not valid UTF-8 text"),
        ("digits.txt", b"123 456.\n", "contains no words"),
        ("missing.txt", None, "cannot read"),
    ],
)
def test_main_bad_input_exits_2(tmp_path, capsys, name, content, message):
    path = tmp_path / name
    if content is not None:
        path.write_bytes(content)
    assert cli.main([str(path)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    lines = captured.err.splitlines()
    assert len(lines) == 1
    assert lines[0].startswith("textstats: error:")
    assert message in lines[0]


def test_main_without_file_argument_exits_2(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main([])
    assert excinfo.value.code == 2
    assert "textstats: error:" in capsys.readouterr().err


# python -m textstats


def test_module_entry_point(sample_file, tmp_path):
    ok = subprocess.run(
        [sys.executable, "-m", "textstats", str(sample_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok.returncode == 0
    assert ok.stdout.startswith("Words: 6\n")

    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    bad = subprocess.run(
        [sys.executable, "-m", "textstats", str(empty)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 2
    assert bad.stdout == ""
    assert bad.stderr.startswith("textstats: error:")
