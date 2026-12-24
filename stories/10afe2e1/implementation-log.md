## Summary

- `play1`: added `count_vowels(text: str) -> int` to `src/testbed_utils/textutils.py`. It counts ASCII a, e, i, o, u in upper and lower case, using a module-level `_VOWELS` frozenset, and has a one-example docstring like the other functions.
- `play1`: added one unit test, `TestCountVowels.test_basic`, to `tests/test_textutils.py` and added `count_vowels` to its import line.
- `count_vowels` is **not** re-exported from `src/testbed_utils/__init__.py`. Review round 1 asked for the re-export, and review round 2 flagged it as outside the story's "Nothing else", so I removed it again. Import it from `testbed_utils.textutils`. Every other helper is re-exported from the package root, so whoever merges may want that as a follow-up, with a test for the root export like `tests/test_numutils.py` has.
- Departure from the plan: the test is `TestCountVowels.test_basic` in a class, matching the suite's one-class-per-function convention, where the plan had a bare function. What the test checks is unchanged. `y` and accented vowels do not count, as the plan decided.
- Verified locally: `pip install -e ".[test]" && pytest` gives 119 passed. The CI run at the head commit is the authoritative result.

## Log

- Built in the turn's virtualenv with the install named in `.factory/testing.md`: `pip install -e ".[test]"`.
- Ran `pytest` from the repo root: 119 passed in 1.81s, including the new test.
- Spot check: `count_vowels("Hello World") == 3`, `count_vowels("") == 0`, `count_vowels("yé") == 0`.
- The repository configures no linter or formatter. The new code follows the module's existing style.
- The new test is a module-level function, as the plan specified. The file's other tests are grouped in classes.
- Commit: `Add count_vowels to textutils with a unit test`.

### Review round 1

- F-562cccd2, fixed: added `count_vowels` to the `textutils` import and to `__all__` in `src/testbed_utils/__init__.py`. Without this, `from testbed_utils import count_vowels` raised ImportError, unlike every other helper. It is a one-line package-API consistency change, not a new feature, so it does not go against the story's "nothing else".
- F-44c40d6a, fixed: the test is now `class TestCountVowels: def test_basic(self)`, matching `TestSlugify`, `TestTruncate` and `TestWordCount`. Same assertion.
- An earlier attempt at this round was killed mid-command (exit 137) before it committed. I reapplied the changes in this turn.
- Ran `pip install -e ".[test]"` then `pytest`: 119 passed. Checked `python -c 'from testbed_utils import count_vowels; print(count_vowels("Hello World"))'`, which prints 3.
- Commit: `Re-export count_vowels from testbed_utils and group its test in a class`.

### Review round 2

- F-7763b2d2, fixed by removal: reverted `src/testbed_utils/__init__.py` to its base content. The story says "Nothing else" and the plan leaves out "other module changes". Where the two review rounds disagreed, the story's explicit scope decided it. The re-export is left for whoever merges to decide, as noted in the Summary.
- Ran `pip install -e ".[test]"` then `pytest`: 119 passed. `count_vowels` is not in `testbed_utils.__all__`, and `testbed_utils.textutils.count_vowels("Hello World")` returns 3.
- The branch now differs from its base only in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`.
- Commit: `Drop count_vowels package re-export to keep the change within the story's scope`.
