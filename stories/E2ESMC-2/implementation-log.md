## Summary

- New command `pdf-pages <file>` in the pdf-extract toolbox. It prints only the page count of one PDF (exit 0). Delivered as `qa/pdf-pages` (mode 755), and also as a `pdf-pages` console script in `pyproject.toml`.
- A file that is missing, damaged, not a PDF, or password-locked gets one stderr line, `This file could not be read: <name as typed>`, with empty stdout and exit 1. pypdf's own wording, warnings and log lines never reach the screen.
- `--help` prints `Counts the pages of a PDF file.` (exit 0). Anything else is refused with `Please give just one file name.` on stderr (exit 2).
- `pdf-extract` is unchanged: the same output, messages and exit codes as on the base branch.
- **Not deliverable until the product owner approves:** the three message lines (Q3); printing `0` for a PDF with 0 pages; strict reading, so slightly malformed files get the message instead of a possibly wrong count; and the extra `pdf-pages` line in `pyproject.toml`.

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
