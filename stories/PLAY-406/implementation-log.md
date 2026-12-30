## Summary

- Adds `make_slug(text: str) -> str` in the new `src/testbed_utils/qa_s3.py`: `&` becomes "and", lower case, each run of characters outside a-z/0-9 becomes one dash, no dash at either end, cut at 20 characters (a dash left by the cut is dropped), and `"untitled"` when nothing is left.
- The length limit is **20**, not the 24 on the Confluence rules page: the developer asked for this during planning.
- `"A&B"` gives `"a-and-b"` (the `&` is padded with spaces); the sources leave this case open and the developer confirmed it.
- Tests in `tests/test_qa_s3.py` cover every rule, plus a run of the docstring example via `doctest.testmod`.

## What was done

Built as planned, with no departures: the module (`_MAX_LENGTH = 20`, `_FALLBACK = "untitled"`, stdlib `re` only) and the parametrized tests from the plan's table. `make_slug` is not exported from `testbed_utils/__init__.py`; `textutils.slugify` is untouched.

## Verification

In the turn's virtualenv: `pip install -q -e ".[test]"` then `pytest tests/test_qa_s3.py` — 10 passed. The full suite was not run in this step. No new dependencies; the test install needs nothing beyond the existing `test` extra.
