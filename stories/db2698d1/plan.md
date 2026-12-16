# Plan: add a `reverse_words` helper (story db2698d1)

## Context
Story "e2e-roam-developer C add a reverse_words helper": add `reverse_words(text)` at the very end of
`src/testbed_utils/textutils.py`. It returns the words of the text in reverse order, joined by single
spaces. Add one small test at the very end of `tests/test_textutils.py`. Nothing else changes.

The plan relies on these facts, checked in the checkout on `halo/feat/db2698d1-20261216-124026`:
- `whisper()` is the last thing in `textutils.py`. No `__all__`, `__main__` block or helper comes after it.
- `class TestWhisper` is the last thing in `tests/test_textutils.py`.
- Doctests are not collected. `pyproject.toml` `[tool.pytest.ini_options]` has `addopts = "-q"` and no
  `--doctest-modules`, and no other config file sets it.

## Changes

The rule for both files: append at the very end of the file, after its current last line. Change no
existing line.

### 1. `src/testbed_utils/textutils.py`
```python


def reverse_words(text: str) -> str:
    """Return the words of *text* in reverse order, joined by single spaces."""
    return " ".join(reversed(text.split()))
```
- `text.split()` with no arguments splits on any whitespace and drops empty pieces. `word_count()` in the
  same file uses this split too (`len(text.split())`). So repeated or leading/trailing whitespace
  collapses, and `""` returns `""`.
- The docstring is one line with no `>>>` example, like `whisper()`. Then the only test the story adds is
  the one in the test file.

### 2. `tests/test_textutils.py`
```python


class TestReverseWords:
    def test_reverses_and_collapses_whitespace(self):
        from testbed_utils.textutils import reverse_words

        assert reverse_words("  the quick   brown fox ") == "fox brown quick the"
```
- **Departure from the file's usual style (for the developer to confirm):** the import is inside the test,
  not on the top import line (`from testbed_utils.textutils import shout, slugify, truncate, whisper, word_count`).
  This keeps the whole change at the very end of the file, as the story requires. The file already imports
  inside a test once (`import pytest` in `TestTruncate.test_negative_limit_raises`). If the developer
  prefers, add `reverse_words` to the top import line instead. That edits one line outside the end of
  the file.

No other files change.

## Verification
`.factory/testing.md` names the local gate as `pip install -q -e ".[test]" && pytest`. The `test` extra
exists in `pyproject.toml` (`test = ["pytest>=8"]`). Run:
```
pip install -q -e ".[test]" && pytest
```
The whole suite must pass, including `TestReverseWords`. `git diff` must show only lines appended at
the end of the two files.
