## Summary

- `play1`: added `count_digits(text: str) -> int` to `src/testbed_utils/textutils.py`. It counts only the ASCII characters `0`–`9`, not other Unicode digits, and has a docstring example. Added one test, `TestCountDigits.test_basic`, to `tests/test_textutils.py`.
- No departures from the plan.
- Verified locally on Python 3.12 with `pip install -e ".[test]"` and `pytest`: 128 passed. The module's doctests also pass.

## Log

- Implemented as plan.md describes: the function goes at the end of the module, and the test class goes after `TestWordCount`.
- Ran `pip install -e ".[test]"` in the turn's virtualenv, then `pytest`: 128 passed in 1.67s.
- Ran `python -m doctest -v src/testbed_utils/textutils.py`: all examples pass. This was a manual check; the suite does not run doctests.
- The repo has no linter or formatter (per `.factory/testing.md`).
