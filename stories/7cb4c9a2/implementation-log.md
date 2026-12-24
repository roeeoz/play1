## Summary

- `play1`: added `count_digits(text: str) -> int` to `src/testbed_utils/textutils.py`. It counts only the ASCII characters `0`–`9`, not other Unicode digits, and has a docstring example. Added one test, `TestCountDigits.test_basic`, to `tests/test_textutils.py`.
- No departures from the plan.
- Verified locally on Python 3.12 with `pip install -e ".[test]"` and `pytest`: 128 passed. The module's doctests also pass.
- Merged `e2e-open-runs/upgrade` back into the branch to fix a merge conflict with the base's new `is_palindrome`. Both functions and both tests are kept. After the merge, 129 tests pass.
- Merged the base again to fix a second conflict, this time with the base's new `count_vowels`. All functions and tests are kept, and 131 tests now pass.
- Merged the base a third time to fix a conflict with the base's new `title_case`. Everything is kept, and 132 tests now pass.

## Log

- Implemented as plan.md describes: the function goes at the end of the module, and the test class goes after `TestWordCount`.
- Ran `pip install -e ".[test]"` in the turn's virtualenv, then `pytest`: 128 passed in 1.67s.
- Ran `python -m doctest -v src/testbed_utils/textutils.py`: all examples pass. This was a manual check; the suite does not run doctests.
- The repo has no linter or formatter (per `.factory/testing.md`).

### Turn 2: merge conflict with the base

- The base `e2e-open-runs/upgrade` had added `is_palindrome` (with `TestIsPalindrome`) in the same places as this story. The platform's merge stopped on conflicts in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`.
- Resolved by keeping both sides. The base's `is_palindrome` comes first and `count_digits` follows it. The test file uses the base's multi-line import with `count_digits` added. `TestIsPalindrome` comes before `TestCountDigits`.
- Committed the merge. `git diff origin/e2e-open-runs/upgrade` now shows only this story's additions (plus its plan folder).
- `pip install -e ".[test]"` then `pytest`: 129 passed. `python -m doctest src/testbed_utils/textutils.py`: passes.

### Turn 3: second merge conflict with the base

- The base had added `count_vowels` (with `TestCountVowels`) at the same spots as this story. The merge conflicted in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`.
- Resolved by keeping both sides. `count_digits` comes after the base's `count_vowels`, and the test import lists both. `TestCountDigits` comes after `TestCountVowels`.
- `git diff origin/e2e-open-runs/upgrade -- src tests` shows only this story's function, its import and its test.
- `pip install -e ".[test]"` then `pytest`: 131 passed. Ran `python -m doctest src/testbed_utils/textutils.py`: passes.

### Turn 4: third merge conflict with the base

- The base had added `title_case` (with `TestTitleCase`) at the same spots as this story. The merge conflicted in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`.
- Resolved by keeping both sides. `count_digits` comes after `title_case`, and `TestCountDigits` comes after `TestTitleCase`. The import kept the merged `count_digits` line, with no conflict.
- `git diff origin/e2e-open-runs/upgrade -- src tests` shows only this story's function, its import and its test.
- `pytest`: 132 passed. Ran `python -m doctest src/testbed_utils/textutils.py`: passes.
