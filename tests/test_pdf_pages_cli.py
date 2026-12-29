"""Tests for the pdf-pages command (E2ESMC-2): the page count of one PDF file."""

import io
import os
import pathlib
import shutil
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import pytest
from pypdf import PdfReader, PdfWriter

from testbed_utils.pdfpages import (
    HELP_LINE,
    REFUSAL_LINE,
    UNREADABLE_TEMPLATE,
    main,
)

ROOT = pathlib.Path(__file__).parent.parent
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
LAUNCHER = ROOT / "qa" / "pdf-pages"

TECHNICAL_WORDS = (
    "Error",
    "Traceback",
    "pypdf",
    "xref",
    "EOF",
    "stream",
    "usage",
    "argument",
    "exception",
    "Object",
)


def run_main(args):
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    exit_code = 0
    with patch("sys.argv", ["pdf-pages"] + args):
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            try:
                main()
            except SystemExit as exc:
                exit_code = exc.code if exc.code is not None else 0
    return exit_code, stdout_buf.getvalue(), stderr_buf.getvalue()


def unreadable(name):
    return UNREADABLE_TEMPLATE.format(name=name) + "\n"


def write_blank_pdf(path, pages):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=612, height=792)
    with open(path, "wb") as fh:
        writer.write(fh)
    return path


def assert_plain(text):
    for word in TECHNICAL_WORDS:
        assert word not in text, f"technical word {word!r} in {text!r}"


# --- Counts checked against a hand count --------------------------------------


class TestCounts:
    def test_invoice_has_four_pages(self):
        path = str(FIXTURES / "invoice_4_pages.pdf")
        assert run_main([path]) == (0, "4\n", "")

    def test_invoice_pages_say_page_n_of_four(self):
        # Independent evidence of the hand count: each printed page says so.
        reader = PdfReader(str(FIXTURES / "invoice_4_pages.pdf"))
        assert len(reader.pages) == 4
        for n, page in enumerate(reader.pages, 1):
            assert f"Page {n} of 4" in page.extract_text()

    def test_nested_page_tree_has_three_pages(self):
        path = str(FIXTURES / "three_pages_nested.pdf")
        assert run_main([path]) == (0, "3\n", "")

    @pytest.mark.parametrize("name", ["sample_form.pdf", "no_fields.pdf"])
    def test_one_page_fixtures(self, name):
        assert run_main([str(FIXTURES / name)]) == (0, "1\n", "")

    def test_generated_twelve_pages(self, tmp_path):
        path = write_blank_pdf(tmp_path / "twelve.pdf", 12)
        assert run_main([str(path)]) == (0, "12\n", "")

    def test_pdf_with_no_pages_prints_zero(self, tmp_path):
        # Pending product owner approval: a valid PDF with 0 pages prints 0.
        path = write_blank_pdf(tmp_path / "none.pdf", 0)
        assert run_main([str(path)]) == (0, "0\n", "")


# --- Unreadable files ----------------------------------------------------------


def _missing(tmp_path):
    return tmp_path / "does_not_exist.pdf"


def _not_a_pdf(tmp_path):
    return FIXTURES / "empty.txt"


def _empty_pdf(tmp_path):
    path = tmp_path / "empty.pdf"
    path.write_bytes(b"")
    return path


def _random_bytes(tmp_path):
    path = tmp_path / "noise.pdf"
    path.write_bytes(bytes(range(256)) * 8)
    return path


def _cut_in_half(tmp_path):
    full = write_blank_pdf(tmp_path / "full.pdf", 12).read_bytes()
    path = tmp_path / "half.pdf"
    path.write_bytes(full[: len(full) // 2])
    return path


def _missing_page(tmp_path):
    # RK2: the file opens, but one page of the tree is gone.
    return FIXTURES / "missing_page.pdf"


def _password_locked(tmp_path):
    return FIXTURES / "encrypted.pdf"


UNREADABLE_CASES = {
    "missing": _missing,
    "not-a-pdf": _not_a_pdf,
    "empty-pdf": _empty_pdf,
    "random-bytes": _random_bytes,
    "cut-in-half": _cut_in_half,
    "missing-page": _missing_page,
    "password-locked": _password_locked,
}


class TestUnreadable:
    @pytest.mark.parametrize("case", list(UNREADABLE_CASES))
    def test_unreadable_file_gets_one_message_and_exit_1(self, case, tmp_path):
        arg = str(UNREADABLE_CASES[case](tmp_path))
        exit_code, stdout, stderr = run_main([arg])
        assert exit_code == 1
        assert stdout == ""
        assert stderr == unreadable(arg)
        assert_plain(stderr.replace(arg, ""))

    def test_folder_is_unreadable_for_now(self, tmp_path):
        # Provisional: E2ESMC-3 replaces this with the per-folder listing.
        assert run_main([str(tmp_path)]) == (1, "", unreadable(str(tmp_path)))

    def test_name_is_shown_as_typed(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert run_main(["march.pdf"]) == (1, "", unreadable("march.pdf"))


# --- Help and refusals -----------------------------------------------------------


class TestHelpAndRefusals:
    def test_help_is_one_line(self):
        assert run_main(["--help"]) == (0, "Counts the pages of a PDF file.\n", "")

    @pytest.mark.parametrize(
        "args",
        [
            [],
            ["a.pdf", "b.pdf"],
            ["-h"],
            ["--help", "x"],
            ["--pages"],
            ["--"],
        ],
        ids=["none", "two", "-h", "help-plus-file", "other-option", "double-dash"],
    )
    def test_refused_with_exit_2(self, args):
        assert run_main(args) == (2, "", "Please give just one file name.\n")

    @pytest.mark.parametrize("line", [HELP_LINE, REFUSAL_LINE, UNREADABLE_TEMPLATE])
    def test_messages_have_no_technical_words(self, line):
        # A guard only: R4 is met by the product owner approving the wording.
        assert_plain(line)
        assert "\n" not in line


# --- The qa/ launcher ------------------------------------------------------------


def run_launcher(*args, launcher=LAUNCHER, env=None, cwd=None):
    # The environment is passed through unchanged: the launcher must find its
    # Python by itself, as it does in a person's shell.
    return subprocess.run(
        [str(launcher), *args],
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd,
        timeout=60,
    )


class TestLauncher:
    def test_launcher_is_an_executable_shell_script(self):
        assert os.access(LAUNCHER, os.X_OK)
        assert LAUNCHER.read_text().startswith("#!/bin/sh\n")

    def test_launcher_counts_pages(self):
        result = run_launcher(str(FIXTURES / "invoice_4_pages.pdf"))
        assert (result.returncode, result.stdout, result.stderr) == (0, "4\n", "")

    @pytest.mark.parametrize("name", ["encrypted.pdf", "missing_page.pdf"])
    def test_launcher_unreadable(self, name):
        arg = str(FIXTURES / name)
        result = run_launcher(arg)
        assert (result.returncode, result.stdout, result.stderr) == (
            1,
            "",
            unreadable(arg),
        )

    def test_launcher_prefers_the_checkouts_venv(self, tmp_path):
        # As in the preview: the package is only in the checkout's .venv
        # (.factory/start.sh), and python3 on PATH does not have it.
        (tmp_path / "qa").mkdir()
        launcher = tmp_path / "qa" / "pdf-pages"
        shutil.copy2(LAUNCHER, launcher)
        venv_bin = tmp_path / ".venv" / "bin"
        venv_bin.mkdir(parents=True)
        venv_python = venv_bin / "python"
        venv_python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        venv_python.chmod(0o755)
        no_python = tmp_path / "empty-path"
        no_python.mkdir()
        env = {"PATH": str(no_python)}
        result = run_launcher(
            str(FIXTURES / "invoice_4_pages.pdf"), launcher=launcher, env=env
        )
        assert (result.returncode, result.stdout, result.stderr) == (0, "4\n", "")

    def test_launcher_ignores_modules_in_the_current_folder(self, tmp_path):
        # A folder of received files may hold a file named like a module the
        # command imports; it must not be run instead of the real one.
        for name in ("pypdf.py", "logging.py", "warnings.py"):
            (tmp_path / name).write_text("raise SystemExit('planted module ran')\n")
        result = run_launcher(str(FIXTURES / "invoice_4_pages.pdf"), cwd=tmp_path)
        assert (result.returncode, result.stdout, result.stderr) == (0, "4\n", "")

    def test_launcher_passes_arguments_through(self):
        result = run_launcher("--help")
        assert (result.returncode, result.stdout, result.stderr) == (
            0,
            HELP_LINE + "\n",
            "",
        )
        result = run_launcher("a.pdf", "b.pdf")
        assert (result.returncode, result.stdout, result.stderr) == (
            2,
            "",
            REFUSAL_LINE + "\n",
        )
