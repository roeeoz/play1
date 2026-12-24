# Plan — e2e-openruns is_palindrome

## Context
The story asks for `is_palindrome(text: str) -> bool` in `testbed_utils.textutils`.
It is case-insensitive, ignores every character that is not a letter or a digit,
and treats the empty string as a palindrome. It also asks for one small unit test
and nothing else.

## The change — `play1`

- `src/testbed_utils/textutils.py`: add `is_palindrome` after `word_count`. Follow the
  module's style: `slugify`, `truncate` and `word_count` each have a docstring with a
  `>>>` example, so this one does too. Add no new imports.
  ```python
  def is_palindrome(text: str) -> bool:
      """Return True if *text* reads the same backwards, ignoring case and
      any character that is not a letter or a digit. The empty string is a
      palindrome.

      >>> is_palindrome("A man, a plan, a canal: Panama")
      True
      """
      folded = "".join(c for c in text if c.isalpha() or c.isdigit()).casefold()
      return folded == folded[::-1]
  ```
- `tests/test_textutils.py`: add `is_palindrome` to the existing import, then add
  `class TestIsPalindrome` with one test, `test_basic`. Each assertion covers one
  rule from the story:
  - `is_palindrome("A man, a plan, a canal: Panama")` is true (case and punctuation are ignored)
  - `is_palindrome("")` is true (empty string)
  - `is_palindrome("No 'x' in Nixon")` is true
  - `is_palindrome("hello")` is false

## Decisions
- **"Letter or digit"** means `c.isalpha() or c.isdigit()`, using Unicode letters and
  digits because the story does not limit it to ASCII. It is not `isalnum()`, which also
  keeps numeric characters that are neither letters nor digits, such as `½` and `Ⅻ`.
- **Case-insensitive** uses `str.casefold()` on the joined string, not on each
  character. One character can fold to several (`ß` becomes `ss`), so folding the whole
  string keeps cases like `"ssß"` correct.
- **The docstring example is not a second test.** The pytest config
  (`[tool.pytest.ini_options]` in `pyproject.toml`) sets only `testpaths = ["tests"]`
  and `addopts = "-q"`, with no `--doctest-modules`. Doctests are not collected,
  so the existing examples are documentation only.
- A string with no letters or digits (e.g. `"!!"`) reduces to empty, so
  it returns `True`. This follows from the empty-string rule.

## Tests / verification
From the repo root, as in `.factory/testing.md`: `pip install -e ".[test]" && pytest`.
The new test and the existing suite must pass. The canonical gate is the CI
`test` job.

## Left out
- No README, CLI, `__init__` export or other module changes, because the story says
  "Nothing else". `textutils` functions are imported from the module directly, as
  the tests do.
- Only one test class with one test, as asked. There is no wider test matrix.

## Departures from the story
None.
