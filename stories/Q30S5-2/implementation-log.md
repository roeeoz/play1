## Summary

- Adds `murmur(text)` in `src/testbed_utils/qa_s5z.py`: it returns the text in lower case between two asterisks (`murmur("Hi")` → `*hi*`).
- Adds `tests/test_qa_s5z.py` (6 cases: the story's example, mixed case with spaces, empty string, already lower case, existing asterisks, digits).
- No other file in play1 changes, and qa-20261203-untrusted is not touched.

## What was done

- Built as the plan says, modelled on `qa_s5.shout`: `str.lower()`, no input validation, no re-export from `testbed_utils/__init__.py`.
- No departures from the plan.

## Verification

- In the turn's virtualenv: `pip install -e ".[test]"` then `pytest tests/test_qa_s5z.py` → 6 passed.
- `python -m doctest src/testbed_utils/qa_s5z.py` → the docstring example passes (the repository's pytest config does not run doctests).
- The full suite was not run here (left to the test step). No screenshots: this is a library function with no UI.
