## Summary

- Adds `stop_slug_sandbox(text)` in the new module `src/testbed_utils/stop_slug_sandbox.py`: it lower-cases the text and joins its whitespace-separated words with hyphens (`"  Hello   Big World "` → `"hello-big-world"`).
- Adds one pytest test, `tests/test_stop_slug_sandbox.py`.
- Nothing else changes: no re-export from `testbed_utils/__init__.py`, no docs, no CLI.

## Build

- Built as the plan says, with no departures. "Words" means `str.split()`: any run of whitespace separates words, and leading or trailing whitespace is dropped. Punctuation is left as it is.
- Verified: `pip install -e ".[test]"` into the turn's virtualenv, then `pytest tests/test_stop_slug_sandbox.py` → 1 passed.
- Not run here: the full suite, which is left to the later steps. This is a library function with nothing on screen, so there are no screenshots.
