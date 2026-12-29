## Summary

- Adds `stop_slug_claude(text)` in the new module `src/testbed_utils/stop_slug_claude.py`: it lower-cases the text and joins its whitespace-separated words with hyphens (`"  Hello   Big\tWorld "` → `"hello-big-world"`). Punctuation stays as it is.
- Adds one pytest test in `tests/test_stop_slug_claude.py`.
- Nothing else changes: the helper is not exported from `testbed_utils/__init__.py`, and `textutils.slugify` is untouched.

## Build

- Followed the plan as written, with no departures.
- Verified: ran `pip install -e ".[test]"` in the turn's virtualenv, then `pytest tests/test_stop_slug_claude.py`. Result: 1 passed.
- Not run here: the full suite. It is left to the later test step and to CI.
- Setup: the factory's documented install (`pip install -e ".[test]"`, per `.factory/testing.md`) already covers this test. No new dependencies.
