# ECOLD-2 — implementation log

## Current state (read this first)
**The page says Good morning, not Good evening.** While the merge request waited on review, a person in the Halo story
chat asked: *"Please make the page say Good morning instead of Good evening, and its test too."* That reverses the
story's AC1 and the approved plan. The request came from the person in the chat, so it was built as asked (commit `b827e17`).

The net diff against `e2e-coldstart-20261217`, outside the plan folder, is now:
- `tests/test_page.py`: the heading check used to build its expected text from `greeting.txt`, so it could
  never catch wrong text. It now asserts the literal `<h1>Good morning</h1>`. This goes beyond the story's
  "change only page/greeting.txt", because the person asked for the test to change too.
- `.factory/setup.sh`: commit `14f84a8`, not made by the build (see below).
- `page/greeting.txt` has no net change. It was `Good morning`, became `Good evening` in `434a422`, and is `Good morning` again in `b827e17`.

## History
1. `434a422`: `page/greeting.txt` `Good morning\n` → `Good evening\n`, as the story and plan asked. 175 tests passed, and
   `curl` against the running page returned `<h1>Good evening</h1>`.
2. `b827e17`, at the person's request in the chat: `page/greeting.txt` back to `Good morning\n` (13 bytes, single LF), and
   `tests/test_page.py` line 22 now asserts `"<h1>Good morning</h1>"` instead of reading the file.

## Note for the reviewer: `.factory/setup.sh`
The `.factory/setup.sh` change (`echo "greeting setup version 1"` → `version 2`) is commit `14f84a8`
("e2e-coldstart: the setup is version 2"). Roee Oz committed it directly to the work branch between build turns.
The build didn't make it.

**Check-round finding F-a4859e69 (left open, deliberately).** The review flagged this file as out of the story's
scope. It suggested two fixes: drop `14f84a8`, or have its author confirm that it belongs here. I didn't drop or revert it.
It is a person's deliberate change, and removing it isn't the build's call. **Action for the person who merges:** confirm that
`14f84a8` belongs in this merge request. If it doesn't, run `git revert 14f84a8` on the branch. The tests don't depend on
`.factory/setup.sh`.

## What I ran and what it showed (for `b827e17`)
1. `pip install -q -e ".[test]" && pytest` from the repo root, in the turn's virtualenv: **175 passed**.
2. The new assertion catches wrong text: with `greeting.txt` temporarily set to `Good evening`,
   `pytest tests/test_page.py` **failed** (AssertionError). With `Good morning` it passes. The temporary edit was not committed.
3. I ran the page itself: `python page/server.py 5188` (a free port, to avoid 5173), then `curl localhost:5188/`. It returned
   `<!doctype html><title>Greeting</title><h1>Good morning</h1>`. I stopped the server afterwards.
4. Linters/formatters: the repository has none configured (`.factory/testing.md`).

## Departures from the plan and the story
- The page now says Good morning, against the story's AC1 and the plan. A person asked for this in the story chat (above).
- `tests/test_page.py` changed, against the story's "change only page/greeting.txt" and the plan's "No test … edit".
  The same person asked for this.
- `.factory/setup.sh` is in the diff from `14f84a8`, which the build didn't make.

## Check-round findings left open (second round)
None of these was fixed in code. Each fix would undo or overrule a person's explicit decision, and making that
call isn't the build's job. The story's owner has to settle the conflict between the published story and the chat request.

- **F-f442bca2 (blocker): AC1 not met, the page says Good morning.** That's true, and it's on purpose: a person asked for it
  in the story chat after the build. Reverting `b827e17` would quietly undo their request. **Story owner, choose one:**
  (a) keep Good evening: run `git revert b827e17` (this restores both the greeting and the test); or
  (b) keep Good morning: update the story and its AC to say so. `page/greeting.txt` then has no net change, and
  the merge request should be re-scoped (it would carry only the test pin and `.factory/setup.sh`) or closed.
- **F-73ba1f7a: `tests/test_page.py` edited and hard-coded to "Good morning".** That was also part of the same chat request
  ("…and its test too"). With (a) the revert takes care of it. If the owner wants a test that catches
  wrong text but keeps Good evening, pin line 22 to `"<h1>Good evening</h1>"` instead.
- **F-a4859e69: `.factory/setup.sh` from `14f84a8`.** This is unchanged from the first round: Roee Oz committed it directly to
  the branch, and the build left it alone. They need to confirm it belongs in this merge request, or run `git revert 14f84a8`.

## Not verified here
- CI on the merge request (`.github/workflows/ci.yml`). Its result at the head commit is the record.
