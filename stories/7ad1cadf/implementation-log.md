## Summary

- Adds `stop_slug_native(text)` in the new module `src/testbed_utils/stop_slug_native.py`: lower-cases the text and joins its whitespace-separated words with hyphens (`"  Hello   Big World "` → `"hello-big-world"`).
- Adds one pytest test, `tests/test_stop_slug_native.py`.
- Nothing else changes: no export from `__init__.py`, no README or pyproject edits.

## Build log

- Built as the plan says, with no departures. Words are split with `str.split()`, so leading, trailing and repeated whitespace is trimmed and collapsed. Empty input returns `""`. Punctuation and accents are kept.
- Verified in the turn's virtualenv (Python 3.14.6) after `pip install -e ".[test]"`, the repository's documented install. `pytest tests/test_stop_slug_native.py` gave 1 passed. I also ran the docstring example with `python -m doctest`, and it passed. pytest does not collect doctests in this repository.
- Not run here: the full suite (left to the later steps), and CI's Python 3.12. The code uses nothing that depends on the Python version.
