# ECOLD-1 — The greeting page says Good afternoon

## Context

The greeting page (`page/`) shows a heading read from `page/greeting.txt`. It
currently says **Good morning**; the story asks it to say **Good afternoon**,
changing only `page/greeting.txt`, with the repository's tests still passing.

How the page works (read in full, no change needed):

- `page/server.py:7` reads `greeting.txt` once at start (`.strip()`), and
  serves `<h1>{GREETING}</h1>`.
- `tests/test_page.py` is the only test of the page. Its one assertion about
  the content is
  `assert f"<h1>{(PAGE / 'greeting.txt').read_text().strip()}</h1>" in page`:
  the expected text comes from `greeting.txt` at test time. The test has no
  fixture and no other assertion on the text, and "Good morning" appears
  nowhere in `tests/`, `src/`, `page/server.py`, the README or the docs. So the
  story's two constraints (change only `greeting.txt`; tests stay green) do not
  conflict, and no test changes.

## Change

One file, one line:

- `page/greeting.txt`: replace `Good morning` with `Good afternoon`, keeping
  the single trailing newline (file is currently `Good morning\n`).

Nothing else in the repository changes: not `server.py`, not the tests, not
README/docs.

Only the platform's own story records go in the plan folder
`stories/ECOLD-1/`: `plan.md`, which the platform writes, and the
`implementation-log.md` the build keeps. The factory's workflow puts them
there, and they are not part of the product change. The story's "change only
page/greeting.txt" applies to the product code. The build adds nothing else
to the plan folder.

## Verification

Per `.factory/testing.md` (the gate is `pytest` after an editable install):

1. `pip install -q -e ".[test]" && pytest` from the repo root: all tests pass.
   `tests/test_page.py` starts the real server on port 5173 and checks that the
   heading matches `greeting.txt`. This covers the acceptance criterion "the
   page's heading is Good afternoon", so no separate manual server check is
   needed.
2. `cat page/greeting.txt` reads `Good afternoon`.
3. `git diff --stat <target branch>...HEAD` shows `page/greeting.txt` as the
   only change outside `stories/ECOLD-1/`.
