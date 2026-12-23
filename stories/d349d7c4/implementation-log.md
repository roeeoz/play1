## Summary

- **play1:** added `qa/20261223b-s3/motto.txt` and `tests/test_qa_20261223b_s3_motto.py`. The test reads the file as UTF-8 text and checks that it holds exactly the expected lines and ends with a newline. No other code or content file changed.
- **Departure from the story (approved in the plan):** the story asks for one line. At the developer's request in the planning chat, the file has two lines: `Small steps, every day` and `Rest, then repeat`. The test checks exactly those two lines, in that order.
- **Verified:** `pip install -q -e ".[test]" && pytest` passes locally, new test included. The CI result at the head commit is the authoritative one.

## Log

- Followed the plan as written. Wrote the motto with `printf` and checked its bytes with `od -c`: two lines, LF endings, no CRLF.
- The test finds the file from the repo root the same way `tests/test_qa_20261223_s3_greeting.py` does, and uses only the standard library.
- Ran `pip install -q -e ".[test]"` in the turn's virtualenv, then `pytest`. The full suite passed, and the new test passes on its own too.
- `git diff --stat main...HEAD` shows only the two new files plus the plan folder (`plan.md`, `approval.json`, which the platform committed). After the run, `git status` showed no stray untracked files.
