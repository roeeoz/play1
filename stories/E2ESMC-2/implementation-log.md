## Summary

- New command `pdf-pages <file>` in the pdf-extract toolbox. It prints only the page count of one PDF (exit 0).
- Delivered as `qa/pdf-pages`, a shell launcher (mode 755) that uses the checkout's `.venv` when there is one, otherwise `python3`. It is also a `pdf-pages` console script in `pyproject.toml`.
- A file that is missing, damaged, not a PDF, or password-locked gets one stderr line, `This file could not be read: <name as typed>`, with empty stdout and exit 1. pypdf's own wording, warnings and log lines never reach the screen.
- `--help` prints `Counts the pages of a PDF file.` (exit 0). Anything else is refused with `Please give just one file name.` on stderr (exit 2).
- `pdf-extract` is unchanged: the same output, messages and exit codes as on the base branch.
- **Not deliverable until the product owner approves:** the three message lines (Q3); printing `0` for a PDF with 0 pages; strict reading, so slightly malformed files get the message instead of a possibly wrong count; and the extra `pdf-pages` line in `pyproject.toml`.
  - Strict reading also turns away some common files that viewers open: files with bytes before `%PDF-`, files with a wrong `startxref` pointer, and files with a key written twice in a page dictionary. Lenient reading counts each of these correctly, but it also gives a wrong count, 3, for the file with a missing page (`missing_page.pdf`). The product owner picks one of the two.
  - Nothing on record shows the product owner approved these items: the only approval is the plan's. Whoever merges should confirm it first.

## Build — 2026-12-29

### What changed (`roeeoz/play1`)
- `src/testbed_utils/pdfpages.py` (new): `count_pages()`, `UnreadablePdfError`, `main()`, and the message constants `HELP_LINE`, `REFUSAL_LINE` and `UNREADABLE_TEMPLATE`. Arguments are checked by hand, without argparse.
- `qa/pdf-pages` (new, `100755`): a Python launcher for `testbed_utils.pdfpages:main`.
- `pyproject.toml`: one added line, `pdf-pages = "testbed_utils.pdfpages:main"`.
- `tests/fixtures/`:
  - `invoice_4_pages.pdf`, printed by Chromium from `invoice_4_pages.html`, which is committed beside it;
  - `three_pages_nested.pdf`, written by hand with a nested page tree;
  - `missing_page.pdf`, the same file except that the root `/Kids` points to object 9, which does not exist, and `/Count` says 4.
- `tests/test_pdf_pages_cli.py` (new): the plan's tests, plus the launcher run on `missing_page.pdf`, and a check that the name is shown as typed.

### Where the build left the plan
- **How pypdf's log lines are silenced.** The plan said to set `disabled = True` on the `pypdf` logger. That did not work: pypdf logs through child loggers such as `pypdf._reader`, which ignore the parent's `disabled` flag. On `missing_page.pdf`, the line `Object 9 0 not defined.` reached stderr above the message. `count_pages()` now raises the `pypdf` logger's level above CRITICAL while it reads, then restores it. Child loggers inherit that level. The tests check stderr exactly, so a leak like this one fails them.
- `"Object"` was added to the list of technical words the tests guard against.

### What was run
- `pip install -e ".[test]"` in the turn's virtualenv, then `pytest tests/test_pdf_pages_cli.py tests/test_pdf_extract_cli.py tests/test_pdfutils.py`: 44 passed. The full suite is left to the test step.
- **R8.** Before the change, `pdf-extract`'s stdout, stderr and exit code were captured for `sample_form.pdf`, `no_fields.pdf`, `encrypted.pdf` and a missing path (src/ was then identical to `origin/e2e-small-calls-base`). The same was captured after the change, and `diff` shows no difference. `git diff` on `pyproject.toml` shows exactly one added line.
- **By hand:**
  - `qa/pdf-pages` gives `4` for the invoice and `3` for the nested file;
  - `encrypted.pdf` and `missing_page.pdf` each get the message, exit 1;
  - `--help` prints one line, exit 0;
  - `a.pdf b.pdf` gives the refusal, exit 2;
  - the `pdf-pages` console script gives the same results.
  
  Screenshot: `pdf-pages-terminal.png`.
- **Hand counts.** The invoice's 4 pages each print "Page N of 4", which the test also checks. The nested file's 3 pages can be counted by reading the file. pypdf in lenient mode counts `missing_page.pdf` as 3; strict mode refuses it, which is the RK2 case.

### Not verified
- No real accountant PDFs were available, so strict mode's effect on slightly malformed real-world files was not tried. This is the trade-off listed for the product owner above.
- The product owner has not approved the wording.

## Fixes after the checks — round 1

### F-cc2d8c39 (the qa/ launcher used the wrong Python) — fixed
- **The problem.** `qa/pdf-pages` was a Python script starting with `#!/usr/bin/env python3`, so it used whatever `python3` came first on PATH. The preview installs the package only into the checkout's `.venv` (`.factory/start.sh`), so there the launcher would have failed with a Python traceback. The test hid this by putting the test's own Python first on PATH.
- **The fix.** `qa/pdf-pages` is now a POSIX shell script. It runs `<checkout>/.venv/bin/python -m testbed_utils.pdfpages "$@"` when that file is executable, and otherwise `python3 -m ...`. It finds its own folder with shell parameter expansion rather than `dirname`, so it runs even when PATH holds no tools. This also keeps Python source out of `qa/` (layout gate, rule 1).
- **The tests.**
  - The launcher tests now run it with the environment unchanged.
  - A new test, `test_launcher_prefers_the_checkouts_venv`, copies the launcher into a temporary folder that has a `.venv/bin/python`, then runs it with a PATH that holds no Python at all.
  - `pytest tests/test_pdf_pages_cli.py tests/test_pdf_extract_cli.py tests/test_pdfutils.py`: 45 passed.
- **By hand, as in the preview.** I ran a copy of the launcher with `PATH=/usr/bin:/bin`, where the system `python3` gives `ModuleNotFoundError: No module named 'testbed_utils'`, and with the package only in `.venv`. It printed `4`, exit 0.
- **Departure from the plan.** The plan asked for a Python launcher (`#!/usr/bin/env python3`). A shell launcher replaces it, for the reasons above.
- **Still possible.** If neither `.venv` nor `python3` has the package installed, Python's own error text still appears. Installing the toolbox is a precondition, as it is for every command here.

### F-719443c5 (strict reading turns away common files) — left open for the product owner
I checked the review's cases against pypdf 7.4.2 on the hand-written 3-page fixture:

| Case | Strict | Lenient |
| --- | --- | --- |
| Bytes before `%PDF-` | refused | 3 |
| Wrong `startxref` | refused | 3 |
| A key written twice in a page dictionary | refused | 3 |
| No `%%EOF` | refused | refused |

The plan said wrong cross-reference offsets are repaired in both modes. That holds for wrong per-object offsets, but a wrong `startxref` pointer is refused in strict mode.

Lenient reading would count these files, but it would also count `missing_page.pdf` as 3 instead of refusing it (RK2). Choosing between the two is a product decision, so the code keeps the approved strict reading. The cases are listed in the Summary for the product owner.

### F-472f8ba4 (no product owner approval on record) — left open
This needs the product owner's approval, which the build cannot give. The Summary says plainly that the story is not deliverable until they approve, and that whoever merges should confirm it.

## Fixes after the checks — round 2

### F-3fea2605 (the launcher put the user's current folder first on Python's import path) — fixed
- **The problem.** The round-1 launcher ran `python -m testbed_utils.pdfpages`. With `-m`, Python puts the current folder first on its import path. So a `pypdf.py`, `logging.py` or similar file in the folder the user runs from would be run instead of the real module.
- **The fix.** The launcher now runs `python -c 'import sys; del sys.path[0]; from testbed_utils.pdfpages import main; main()' "$@"`. With `-c`, the first entry on the import path is `""`, the current folder, and it is removed before anything is imported. `-P` would do the same, but it needs Python 3.11, and the project declares `>=3.10`. The user's arguments still reach `main()` as `sys.argv[1:]`.
- **The tests.**
  - New `test_launcher_ignores_modules_in_the_current_folder`: runs the launcher with `cwd` set to a folder holding a `pypdf.py`, a `logging.py` and a `warnings.py` that each exit if they are run, and expects `(0, "4\n", "")`.
  - New `test_launcher_passes_arguments_through`: checks that `--help` and the refusal work through the launcher.
- **Checked by hand.** The round-1 launcher, run from a folder holding a planted `pypdf.py`, exited 1 with the planted text. The new launcher printed `4`.
- **Ran.** `pytest tests/test_pdf_pages_cli.py tests/test_pdf_extract_cli.py tests/test_pdfutils.py`: 47 passed.

### F-719443c5 and F-472f8ba4 — still left open
Both need the product owner, as round 1 says: choosing strict or lenient reading, and approving the wording and decisions listed in the Summary. Neither can be settled in code.
