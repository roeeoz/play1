## Summary

- Adds the new module `src/testbed_utils/stop_slug_sandbox.py` with three helpers:
  - `stop_slug_sandbox(text)`: lower-cases the text and joins its whitespace-separated words with hyphens (`"  Hello   Big World "` → `"hello-big-world"`).
  - `shout_sandbox(text)`: upper-cases the text. The developer asked for it in the story chat.
  - `whisper_sandbox(text)`: lower-cases the text. The developer asked for it in the story chat.
- Adds one pytest test, `tests/test_stop_slug_sandbox.py`, which covers `stop_slug_sandbox` only.
- Nothing else changes: no re-export from `testbed_utils/__init__.py`, no docs, no CLI.

## Build

- Built as the plan says, with no departures. "Words" means `str.split()`: any run of whitespace separates words, and leading or trailing whitespace is dropped. Punctuation is left as it is.
- Verified: `pip install -e ".[test]"` into the turn's virtualenv, then `pytest tests/test_stop_slug_sandbox.py` → 1 passed.
- Not run here: the full suite, which is left to the later steps. This is a library function with nothing on screen, so there are no screenshots.

## Chat change: `shout_sandbox` (two commits)

- play1: added `shout_sandbox(text)` (upper-cases) to `stop_slug_sandbox.py` in its own commit (`ed2f6c4`), then added its one-line docstring in a second commit (`c8b6775`), as the developer asked.
- The developer also asked for a foreground `sleep 240` between the two commits. The tool environment blocked that command, so the wait never ran and the docstring commit followed straight after. The platform then stopped the turn. Both commits were in the workspace and checked at the start of the next turn.
- Departs from the approved plan, which says "nothing else": the developer asked for this extra function in the story chat. It has no test, because the story asks for one test only. It was checked by hand (`shout_sandbox("Hi")` → `"HI"`).

## Chat change: `whisper_sandbox`

- play1: added `whisper_sandbox(text)` to `stop_slug_sandbox.py`, with a one-line docstring. It lower-cases the text.
- Ran: `pip install -e ".[test]"` in the turn's virtualenv, a manual call (`whisper_sandbox("Hello WORLD")` → `"hello world"`), and `pytest tests/test_stop_slug_sandbox.py` → 1 passed.
- Departs from the plan for the same reason as above: the developer asked for it, and no test was added for it.

## Review fixes

- Fixed: the module docstring of `stop_slug_sandbox.py` now covers all three helpers ("Sandbox text helpers: slug, upper-case and lower-case."). Ran `pytest tests/test_stop_slug_sandbox.py` → 1 passed.
- Left open: there are still no tests for `shout_sandbox` and `whisper_sandbox`. The story asks for exactly one test, and the developer did not ask for tests when requesting these helpers. Whether to add them is the developer's call.
