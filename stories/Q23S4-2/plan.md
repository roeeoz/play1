# Plan — Q23S4-2: greeting page in qa/20261223-s4/

## Context
The story (QA-20261223-S4 Y) asks for a static page `qa/20261223-s4/greeting.html`
whose heading is the greeting line kept in `qa/20261223-s4/greeting.txt`. The
other story, Q23S4-1, adds that file. The page has no JavaScript, and a tiny Python
unittest `qa/20261223-s4/test_greeting.py` sits beside it. Nothing outside
`qa/20261223-s4/` changes.

Repo `play1`, work branch `halo/feat/q23s4-2-20261223-145139`, cut from `main`
at `ede6b4d`.

## Unfinished dependencies
- **Q23S4-1 (adds `qa/20261223-s4/greeting.txt`). Not Done.** Checked on
  2026-12-23: `qa/20261223-s4/` does not exist on any branch, no commit
  touches it (`git log --all`), and `git ls-remote origin` shows no Q23S4-1
  branch under any name; the only `q23s4` ref is this story's own branch. The
  story is on the built-in tracker, which holds no text for Q23S4-1 that I can
  read. The greeting text is therefore unknown.
  - **How the work proceeds without it:** without JavaScript, a static page
    cannot read `greeting.txt` at runtime, so the heading has to be a copy of
    the line. The build writes the page with a provisional heading,
    `Hello from QA-20261223-S4`. It writes the test so that it compares the
    page's `<h1>` with `greeting.txt` and **skips** (`unittest.skipUnless`)
    while `greeting.txt` is absent. The build does **not** create
    `greeting.txt`, because that file belongs to Q23S4-1 and creating it here
    would conflict with that story.
  - **What remains once it is Done:** rebase onto `main` with Q23S4-1 merged.
    Set the `<h1>` text to the line in `greeting.txt`, then run the test,
    which then runs instead of skipping and must pass. Build-time guard: before
    committing, run `git fetch origin main` and look for
    `qa/20261223-s4/greeting.txt`. If the file has landed, rebase first and use
    its line right away.

## Change (play1)
1. **`qa/20261223-s4/greeting.html`**: a minimal HTML5 document: doctype,
   `<html lang="en">`, `<meta charset="utf-8">`, `<title>QA-20261223-S4</title>`,
   and a body that holds exactly one `<h1>` with the greeting line, HTML-escaped.
   It has no `<script>` element and no `on*=` attribute. Its markup follows the
   plain document that `render_page()` in `qa/qa_20261218_s1_web.py` returns.
   That document is a doctype, a `<head>` with a charset `<meta>` and a
   `<title>`, and a body with an `<h1>`; it has no script. Only the markup is
   followed: no Python server.
2. **`qa/20261223-s4/test_greeting.py`**: stdlib `unittest` only, with a
   `__main__` guard. Paths come from `pathlib.Path(__file__).parent`. It has
   these tests:
   - `test_has_no_javascript`: the page contains no `<script` and no
     `on[a-z]+=` attribute (case-insensitive).
   - `test_heading_matches_greeting_txt`: uses `html.parser.HTMLParser` to
     extract the single `<h1>` text, then asserts it equals the first line of
     `greeting.txt` with its whitespace stripped. Skipped when `greeting.txt`
     is missing.
3. Commit on the work branch as `Q23S4-2: greeting page in qa/20261223-s4/`.
   The push and the MR are left to the platform.
4. **Implementation log (`stories/Q23S4-2/implementation-log.md`)**: its
   *Summary* becomes the MR description, so it must open with
   **Started ahead of its dependencies**, naming Q23S4-1. It gives:
   - the workaround: a provisional `<h1>`, and the heading test skipped while
     `greeting.txt` is absent;
   - the work left: rebase onto `main` with Q23S4-1, set the `<h1>` to its
     line, and run the heading test so that it passes rather than skips.

   Write this opening even if the build-time guard finds Q23S4-1 has landed and
   uses the real line. In that case, it says the workaround was not needed in
   the end and that no work is left.

## Decisions
- **Heading copied, not read at runtime:** "no JavaScript" rules out loading
  the file in the browser. The test keeps the copy in sync instead.
- **"First line, stripped":** the test reads the greeting this way so that a
  trailing newline in `greeting.txt` does not break the match.
- **Two test methods in one tiny file:** the no-JS check is kept because it is
  the only check of the story's "No JavaScript". It is three lines, so the
  test file stays tiny.
- **No `tests/` or CI change:** `pyproject.toml` sets
  `[tool.pytest.ini_options] testpaths = ["tests"]`, so a plain `pytest` (CI's
  gate) does not collect `qa/`, and the story forbids changes outside `qa/20261223-s4/`. The
  test runs directly (see Verification), the same way the existing `qa/`
  scripts do.

## Departures from the story
- Until Q23S4-1 lands, the heading is a provisional text, not the line from
  `greeting.txt`, and the heading test is skipped rather than passing. The
  file does not exist yet, and this story must not create it.
- The branch also adds `stories/Q23S4-2/` (`plan.md`, `implementation-log.md`).
  The platform writes these documents on every story's work branch, so they are
  not part of the story's change. Every file of the change itself is under
  `qa/20261223-s4/`.

## Verification
- `python3 -m unittest -v qa/20261223-s4/test_greeting.py` from the repo root:
  the no-JS test passes, and the heading test is skipped (or passes once
  `greeting.txt` exists).
- Negative check: temporarily put a `<script>` in the page and confirm the
  test fails, then revert.
- `git diff --stat origin/main...HEAD` shows only `qa/20261223-s4/*`, plus
  the platform's plan-folder docs under `stories/Q23S4-2/`. Any other path is a
  failure.
- The log's *Summary* opens with *Started ahead of its dependencies* and names
  Q23S4-1, with its workaround and the work left.
- Repo gate from `.factory/testing.md`: `pip install -q -e ".[test]" && pytest`
  still passes. No `CI_FAIL` file exists at the repo root.
