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
  def is_palindrome(value: str) -> bool:
      """Return True if *value* reads the same backwards, ignoring case and
      any character that is not a letter or a digit. Letters and digits both
      count: digits are kept and compared like letters. The empty string is a
      palindrome.

      >>> is_palindrome("A man, a plan, a canal: Panama")
      True
      """
      folded = "".join(c for c in value if c.isalpha() or c.isdigit()).casefold()
      return folded == folded[::-1]
  ```
- `tests/test_textutils.py`: add `is_palindrome` to the existing import, then add
  `class TestIsPalindrome` with one test, `test_basic`. Each assertion covers one
  rule from the story:
  - `is_palindrome("A man, a plan, a canal: Panama")` is true (case and punctuation are ignored)
  - `is_palindrome("")` is true (empty string)
  - `is_palindrome("No 'x' in Nixon")` is true
  - `is_palindrome("hello")` is false
  - `is_palindrome("12321")` is true (digits count)

## Decisions
- **The parameter is named `value`, not `text`**, as the developer asked. The signature
  is `is_palindrome(value: str) -> bool`.
- **The docstring says that digits count**, as the developer asked: digits are kept and
  compared like letters.
- **"Letter or digit"** means `c.isalpha() or c.isdigit()`, using Unicode letters and
  digits because the story does not limit it to ASCII. It is not `isalnum()`, which also
  keeps numeric characters that are neither letters nor digits, such as `½` and `Ⅻ`.
- **Case-insensitive** uses `str.casefold()` on the joined string, not on each
  character. One character can fold to several (`ß` becomes `ss`), so folding the whole
  string keeps cases like `"ssß"` correct.
- **The docstring example is not a second test.** This was checked in the repo:
  - `[tool.pytest.ini_options]` in `pyproject.toml` sets only `testpaths = ["tests"]`
    and `addopts = "-q"`, with no `--doctest-modules`.
  - The repo has no `conftest.py`, `setup.cfg`, `tox.ini` or `pytest.ini`.
  - This branch has no `.github/` directory, so no CI command line adds doctest flags.
  - Only `tests/test_hello.py` and `tests/test_numutils.py` run doctests, and each
    targets its own module (`doctest.testmod(hello)` and `doctest.testmod(numutils)`).
    `tests/test_textutils.py` runs none.

  The builder must not add a doctest run for `textutils`.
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
- The parameter is `value`, where the story's signature says `text`. The developer
  asked for this. A caller passing the argument by keyword must use `value=`.
