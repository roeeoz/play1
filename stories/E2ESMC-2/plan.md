# Plan — E2ESMC-2: the page count of one PDF file, in one command

## Context
Accountants want to know how many pages a PDF has without opening it. This story adds a new command, `pdf-pages <file>`, to the pdf-extract toolbox in `roeeoz/play1`:
- A readable PDF prints only its page count and exits 0.
- A file that can't be read prints one plain-English line on stderr, prints nothing on stdout, and exits 1.
- `--help` prints one line and exits 0.
- Anything else is refused with one stderr line and exit 2.

The command is delivered in `qa/`, following the PRD's working assumption for Q5. `pdf-extract` stays exactly as it is. The work branch is `halo/feat/e2esmc-2-20261229-113712`, cut from `e2e-small-calls-base`. E2ESMC-3 (folders) builds on this story: it reuses `count_pages` and the "could not be read" message.

## The change — `roeeoz/play1`
- **Create `src/testbed_utils/pdfpages.py`.** It holds:
  - `count_pages(path: str) -> int`, which raises `UnreadablePdfError` (a new `Exception` subclass in this module) whenever the count can't be trusted;
  - `main()`, the CLI;
  - the messages, as module constants `HELP_LINE`, `REFUSAL_LINE` and `UNREADABLE_TEMPLATE`.
- **Create `qa/pdf-pages`.** A Python launcher: `#!/usr/bin/env python3`, then `from testbed_utils.pdfpages import main; main()`. Commit it with mode 755: run `git update-index --chmod=+x`, then check `git ls-files -s qa/pdf-pages` shows `100755`. This is the qa/ delivery required by R7 and Q5. Like every test here, it needs the package to be installed.
- **Edit `pyproject.toml`.** Add one line, `pdf-pages = "testbed_utils.pdfpages:main"`, under `[project.scripts]`, so that `pdf-pages` works as typed, like `pdf-extract`. No other line changes, and the `pdf-extract` line stays byte-identical. This goes beyond the story; see "Where this departs".
- **Create `tests/fixtures/invoice_4_pages.pdf`.** Chromium makes it from a small HTML invoice whose 4 pages each print `Page N of 4`. Chromium is in `/ms-playwright/chromium-*/chrome-linux*/chrome`; use `--headless --no-sandbox --no-pdf-header-footer --print-to-pdf`. Commit the HTML beside it as `invoice_4_pages.html`, so the fixture can be rebuilt.
- **Create `tests/fixtures/three_pages_nested.pdf`.** A small PDF written by hand as text, with a nested page tree (Pages → Pages + Page) holding 3 pages. A person can count its pages by reading the file.
- **Create `tests/fixtures/missing_page.pdf`.** The same hand-written file, except the root `/Kids` points to an object that doesn't exist and `/Count` says 4. Its trailer and cross-reference table are intact, so the file still opens.
- **Create `tests/test_pdf_pages_cli.py`** (see Tests).
- **Not touched:** `src/testbed_utils/pdfutils.py`, its tests and `__init__.py` (R8). The `pdf-extract` messages also stay as they are (PRD Q4).

## Decisions
- **Arguments are checked by hand** on `sys.argv[1:]`, as `play1_cli.py` does, not with argparse. Argparse prints multi-line technical `usage:`/`error:` text.
  - `["--help"]`: stdout `Counts the pages of a PDF file.`, exit 0.
  - Exactly one argument that doesn't start with `-`: the file is counted.
  - Anything else: stderr `Please give just one file name.`, empty stdout, exit 2. This covers no arguments, two arguments, `-h`, `--help x`, `--` and any other option.
  - A file whose name starts with `-` can be given as `./-name.pdf`.
- **The unreadable message** is `This file could not be read: <argument as typed>`, on stderr, with exit 1. The name is shown as the user typed it, so a path stays a path, for example `This file could not be read: /home/dana/Invoices/march.pdf`. pypdf's own error text is never shown (RK1).
- **Counting.** Open the file with `PdfReader(path, strict=True)`, then count with `len(reader.pages)`.
  - In pypdf 7.4.2, `len(reader.pages)` walks the page tree rather than trusting `/Count`. A file whose `/Count` says 7 while the tree holds 3 pages correctly gives 3.
  - **Checked here:**
    - In strict mode, `missing_page.pdf` is rejected ("Could not find object") and so is a file with one cut-off page object. In lenient mode both quietly give 3.
    - Wrong xref offsets are repaired in both modes, and the count is still correct.
    - A 3-page PDF printed by Chromium reads fine in strict mode.
- **The cost of strict mode (R1 risk).** Some real-world PDFs are slightly malformed but open fine in a viewer, and strict mode may reject them with the message. There were no real accountant samples to try it on. So the merge request lists this trade-off for the product owner to decide, alongside the message wording: either the message, or a lenient mode that may miscount.
- **What counts as unreadable (`UnreadablePdfError`):**
  - the file doesn't exist, or can't be read because of permissions;
  - the path is a folder (for now, see below);
  - the file is empty, isn't a PDF, or is damaged;
  - the file is encrypted (`reader.is_encrypted`), even if it opens with an empty password, which matches `pdf-extract`.
- **The broad `except Exception`** wraps only the opening and counting inside `count_pages`. Argument handling and printing sit outside it, so a bug in the program surfaces as a bug, not as "could not be read".
- **A PDF with 0 pages prints `0`** and exits 0. It is a valid file, and 0 is its true count. This is listed for the product owner to approve.
- **A folder gets the unreadable message, exit 1.** This is provisional and replaced in E2ESMC-3. The test for it is named and commented to say so.
- **No technical text on stderr.** While reading, `main()` turns off the `pypdf` logger (`disabled = True`) and ignores warnings (`warnings.catch_warnings()` + `simplefilter("ignore")`).

## Tests — `tests/test_pdf_pages_cli.py`
Most tests call `main()` in-process, through the `run_main(args)` helper copied from `tests/test_pdf_extract_cli.py`.
- **Counts checked against a hand count:**
  - `invoice_4_pages.pdf` gives `(0, "4\n", "")`. As independent evidence, the test also checks that page N's text contains `Page N of 4`.
  - `three_pages_nested.pdf` gives `"3\n"`.
  - `sample_form.pdf` and `no_fields.pdf` give `"1\n"`.
- **Count from generated files:** a 12-page PDF made in `tmp_path` with `PdfWriter` gives `"12\n"`. This is not a hand count.
- **A PDF with 0 pages** (`PdfWriter()` with no pages) gives `(0, "0\n", "")`.
- **Unreadable files.** Each gives exit 1, empty stdout, and stderr exactly `This file could not be read: <arg>\n`:
  - a missing path;
  - `tests/fixtures/empty.txt`;
  - an empty `.pdf`;
  - random bytes;
  - the 12-page PDF cut in half;
  - `missing_page.pdf` (the RK2 case: the file still opens but a page is gone);
  - `encrypted.pdf`;
  - a folder (provisional).
- **Help:** `--help` gives `(0, "Counts the pages of a PDF file.\n", "")`.
- **Refusals:** `[]`, `[a, b]`, `["-h"]`, `["--help", "x"]`, `["--pages"]`, `["--"]` each give exit 2, empty stdout, and stderr exactly `Please give just one file name.\n`.
- **Technical words:** no message contains `Error`, `Traceback`, `pypdf`, `xref`, `EOF`, `stream`, `usage`, `argument` or `exception`. This is a guard, not proof of R4. R4 is met by the product owner approving the wording.
- **The qa/ launcher:**
  - Assert `qa/pdf-pages` is executable and starts with the shebang.
  - Run it directly, as `[path, file]` rather than through `sys.executable`, with `dirname(sys.executable)` first on `PATH`. Check it prints `4\n` for the invoice, and gives exit 1 and the message for `encrypted.pdf`.
- **R8:** the existing `tests/test_pdf_extract_cli.py` and `tests/test_pdfutils.py` stay unedited and must stay green.
- The repository's gate (`pytest`) runs all of these.

## Verification
- `pip install -e ".[test]" && pytest` passes.
- **R8 baseline:**
  - Before the change, from a worktree of `origin/e2e-small-calls-base`, capture `pdf-extract` stdout, stderr and exit code for `sample_form.pdf`, `no_fields.pdf`, `encrypted.pdf` and a missing path.
  - After the change, capture the same and `diff`. It must show no difference.
  - `git diff origin/e2e-small-calls-base -- pyproject.toml` must show exactly one added line.
- **By hand:**
  - `qa/pdf-pages tests/fixtures/invoice_4_pages.pdf` prints `4`.
  - The same command on `encrypted.pdf` prints the message and exits 1.
  - `--help` prints one line.
  - `a b` exits 2.

## Delivery precondition
The story requires the product owner to approve every message before delivery.
- The build finishes the code, but the log and the merge request say plainly that the story is **not deliverable until the product owner approves**:
  - the three message lines, including the path example above;
  - printing `0` for a PDF with 0 pages;
  - strict reading, so that slightly malformed files get the message;
  - the extra `pdf-pages` command in `pyproject.toml`.
- The story isn't reported as done until then.

## Where this departs from the story
- **Wording:** the messages use the working-assumption wording from Q3, which is still waiting for approval (see above).
- **A second way to run it:** the `pdf-pages` console script in `pyproject.toml`, beside `qa/pdf-pages`. The story names only qa/, but the product owner's request is for users to run `pdf-pages <file>`, and this is how the toolbox ships commands. It runs the same `main()`, and is listed for approval. If the product owner declines, it is removed: one line in `pyproject.toml`.
- **`-h` is refused**, because the story allows no option except `--help`.
- **A PDF with 0 pages prints `0`** rather than the message. The story doesn't cover this case; the product owner approves it.
- **A folder gets the unreadable message**, provisionally, until E2ESMC-3.

## Left out
- Folders, other options, other output formats (E2ESMC-3, or out of scope).
- Changing `pdf-extract`'s messages (PRD Q4).
- README changes.
