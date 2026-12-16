# SBX-7 — e2e-final: add an is_palindrome helper

## Context

Story SBX-7 asks for a function `is_palindrome(text)` in the package, next to the
other string helpers. It must ignore case and spaces. The story also asks for one
short test.

What the checkout shows:
- The string helpers live in `src/testbed_utils/textutils.py` (`slugify`, `truncate`,
  `word_count`, `shout`, `whisper`, `reverse_text`). `pyproject.toml` uses a `src/`
  layout, so the module is `testbed_utils.textutils`.
- No palindrome helper exists yet (`git grep -i palindrome` finds nothing in `src/` or `tests/`).
- `tests/test_textutils.py` imports the helpers on one line and has one test class per
  function. The most recent helper story (SBA-3, `reverse_text`) followed this pattern.

## Changes

1. **`src/testbed_utils/textutils.py`**: append after `reverse_text`, the last function.
   Use the same style as the other helpers: a type-hinted signature and a docstring with
   a `>>>` example.

   ```python
   def is_palindrome(text: str) -> bool:
       """Return True if *text* reads the same backwards, ignoring case and spaces.

       >>> is_palindrome("Never odd or even")
       True
       """
       normalized = text.replace(" ", "").casefold()
       return normalized == normalized[::-1]
   ```

   How it behaves:
   - It removes only the space character `" "`, as the story says. It does not remove
     other whitespace (tabs, newlines) or punctuation.
   - `casefold()` handles case, the same way `lower()` does for ASCII.
   - An empty string, or a string of only spaces, counts as a palindrome (`True`).

   The docstring example is documentation only. pytest does not run it, because
   `--doctest-modules` is not set in `pyproject.toml`.

2. **`tests/test_textutils.py`**: add `is_palindrome` to the import line on line 1
   (it holds the other helpers' names), and add one short test at the end of the file:

   ```python
   class TestIsPalindrome:
       def test_ignores_case_and_spaces(self):
           assert is_palindrome("Never odd or even")
           assert not is_palindrome("hello")
   ```

## Out of scope

- Not exported from `src/testbed_utils/__init__.py`. The story does not ask for it, and
  the last helper story (SBA-3, `reverse_text`) did not export its helper either.
- Punctuation and non-space whitespace are not ignored, because the story names only
  case and spaces.
- No README, CI or other file changes.

## Verification

From the repo root, run the local gate named in `.factory/testing.md`:

```
pip install -q -e ".[test]" && pytest
```

The whole suite must pass, `TestIsPalindrome` included. After the platform pushes the
branch, CI runs the same `pytest` on the merge request.
