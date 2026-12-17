# ECOLD-2 — e2e-coldstart: the greeting page says Good evening

## Context
The greeting page (`page/`) shows the text of `page/greeting.txt` as its `<h1>` heading.
That file holds `Good morning\n`. The story asks for the page to show **Good evening**,
by changing only `page/greeting.txt`, with the tests still passing.

Repo: `roeeoz/play1`, work branch `halo/feat/ecold-2-20261217-155957`, target `e2e-coldstart-20261217`.

## What exists (checked in the checkout)
- `page/server.py:7` reads `greeting.txt` once at startup (`.read_text(encoding="utf-8").strip()`),
  and `do_GET` serves `<h1>{GREETING}</h1>`. No code change is needed.
- `tests/test_page.py:22` builds its expected heading from the file:
  `f"<h1>{(PAGE / 'greeting.txt').read_text().strip()}</h1>"`. It follows the new text, so it needs no change.
- A grep over the whole checkout (everything except `.git`, including `stories/`, `.github/` and
  `tests/fixtures/`) for `Good morning`, `Good evening` and `greeting.txt` finds only three files:
  `page/greeting.txt`, `page/server.py` and `tests/test_page.py`. Nothing else hard-codes the text.
- CI (`.github/workflows/ci.yml`): job `test` runs `pip install -e ".[test]"` then `pytest`; job `gate`
  fails only if a `CI_FAIL` file exists at the repo root. Neither has fixtures tied to the greeting.
- Gate (`.factory/testing.md`): `pip install -q -e ".[test]" && pytest`, from the repo root.

## Change
1. `page/greeting.txt`: replace `Good morning` with `Good evening`. Keep the single trailing LF
   (the file is exactly `Good evening\n`, 13 bytes, no CR).

That is the only product change. No test, server, CI or README edit.

The build also writes its log, `stories/ECOLD-2/implementation-log.md`. That isn't extra scope.
The platform's workflow says each build keeps that log in the story's plan folder, and a change
only inside the plan folder doesn't count toward the merge request. The code diff the reviewer
sees is still `page/greeting.txt` alone.

## Verification
1. Before running the tests, grep the checkout again (excluding `.git`) for `Good morning`.
   After the edit it should be gone. If any file outside `page/greeting.txt` still needs it to pass,
   stop and ask the developer: changing that file would break the story's "change only" rule.
2. `git diff --stat origin/e2e-coldstart-20261217...HEAD -- . ':!stories/ECOLD-2'` lists only
   `page/greeting.txt`. Running it without the exclusion also shows the log, and nothing else.
3. Run `pip install -q -e ".[test]" && pytest` from the repo root. It must pass, including
   `tests/test_page.py`, which covers AC1: it starts the page and checks the heading matches the file.
   `tests/test_page.py` needs port 5173 free (it was free when this plan was written).
   If the test fails with "port 5173 is taken", don't stop whatever holds the port. Report it and ask.
4. Write the commands and their results in `stories/ECOLD-2/implementation-log.md`.

## Departures from the story
None. The log in step 4 lives in the plan folder (see Change), not in the product code.
