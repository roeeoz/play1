# Plan — count_digits (story 7cb4c9a2)

## Context
The story asks for one new text helper, `count_digits(text: str) -> int`, in
`src/testbed_utils/textutils.py`. It counts the characters `0`–`9` in `text`. The story asks for one small unit test and ends with "Nothing else; there is no open decision."

## The change — repo `play1`
1. **`src/testbed_utils/textutils.py`**: add `count_digits` at the end of the module, after `word_count`. Give it a one-line docstring and a doctest example in the module's style, e.g. `count_digits("a1b22c333")` → `6`.
2. **`tests/test_textutils.py`**: add `count_digits` to the existing `from testbed_utils.textutils import ...` line, and add a `TestCountDigits` class after `TestWordCount` with one test.

## Decisions
- **Signature:** `count_digits(text: str) -> int`, as the story gives it.
- **Only ASCII `0`–`9` count:** use `sum(1 for ch in text if "0" <= ch <= "9")`. Do not use `str.isdigit()` or `str.isdecimal()`. Those also count other Unicode digits such as `"²"` or `"٣"`, and the story names only the characters 0–9.
- **Empty string** returns `0`. This needs no special branch.
- **The docstring example is documentation, not a second test.** Every function already in `textutils.py` (`slugify`, `truncate`, `truncate_middle`, `word_count`) has a `>>>` example in its docstring, so `count_digits` gets one too. Nothing runs the examples in `textutils`:
  - The pytest config in `pyproject.toml` is `addopts = "-q"`, with no `--doctest-modules`.
  - The repo has no `pytest.ini`, `setup.cfg`, `tox.ini` or `conftest.py`.
  - Only `tests/test_hello.py` and `tests/test_numutils.py` call `doctest.testmod`, and only on their own modules.

  So `TestCountDigits` stays the story's one test.

## Tests (`tests/test_textutils.py::TestCountDigits`)
- One test, as the story asks: `count_digits("a1b22c333") == 6`.

## Left out (because of "Nothing else")
- No export from `testbed_utils/__init__.py` and no change to `__all__`.
- No README or docs change.
- No extra tests for edge cases such as Unicode digits or an empty string.

## Departures from the story
- None.

## Verification
This is the repo's own setup, not one this plan invents. `.factory/testing.md` names it as the complete pre-merge check: `pip install -e ".[test]"`, then `pytest` from the repo root, on Python 3.12. It is the same as the `test` job in `.github/workflows/ci.yml`. Run those two commands. The whole suite must pass, including the new test.
