# 48fd5a69 — e2e-roam-skeptic: add a `count_vowels` helper

## Context
The story asks for `count_vowels(text)` in `src/testbed_utils/textutils.py`. It returns how many of the letters a, e, i, o, u appear in the text, counting both upper and lower case. The story also asks for the helper to be exported from the package like the other helpers, for one short test, and for nothing else.

What the repo already has (checked on the work branch at `56960d9`):
- `src/testbed_utils/textutils.py` holds `slugify`, `truncate`, `word_count`, `shout` and `whisper`. Its module docstring says new helpers are added there.
- `src/testbed_utils/__init__.py` re-exports each helper with `from testbed_utils.textutils import shout, slugify, truncate, whisper, word_count` and lists each name in `__all__`, in alphabetical order.
- `tests/test_textutils.py` imports from `testbed_utils.textutils` and has one `Test<Name>` class per helper. Recent single-helper stories (SBX-3 `shout`, SBX-4 `whisper`) added one test each.
- pytest does not collect doctests (`addopts = "-q"` and no `--doctest-modules`), so a `>>>` example in a docstring is documentation only.

## Changes (repo `roeeoz/play1`, branch `halo/feat/48fd5a69-20261216-123327`)

1. **`src/testbed_utils/textutils.py`**: add at the end of the file, after `whisper`:
   ```python
   def count_vowels(text: str) -> int:
       """Count the vowels a, e, i, o, u in *text*, in upper or lower case.

       >>> count_vowels("Hello World")
       3
       """
       return sum(1 for ch in text if ch in "aeiouAEIOU")
   ```
   - Each character of the text is checked against the ten letters `aeiouAEIOU`. The text is deliberately not lower-cased first, because `str.lower()` can turn one character into more than one. For example, `"İ"` (U+0130) lower-cases to `"i"` followed by a combining dot, and that `i` would then be counted.
   - As a result, only the five ASCII letters count, in either case. `y` does not count, and neither does any accented or other non-ASCII character (`é`, `İ`), because the story names exactly five letters.
   - An empty string returns `0`.
   - The vowel set is written inline, so the module gets no new names other than `count_vowels`.

2. **`src/testbed_utils/__init__.py`**: export it the same way as the other helpers:
   - Change the `textutils` import to `count_vowels, shout, slugify, truncate, whisper, word_count`.
   - Add `"count_vowels"` to `__all__` in alphabetical order. The list currently starts with `"days_between"`, which was checked in the file, so `"count_vowels"` goes first.

3. **`tests/test_textutils.py`**:
   - Add `count_vowels` to the existing import: `from testbed_utils.textutils import count_vowels, shout, slugify, truncate, whisper, word_count`.
   - Add one short test that covers mixed case and letters that are not vowels:
   ```python
   class TestCountVowels:
       def test_counts_upper_and_lower_case(self):
           assert count_vowels("Hello WORLD, AEIOU aeiou!") == 13
   ```
     The count is 13: `e` and `o` in "Hello", `O` in "WORLD", then five in "AEIOU" and five in "aeiou".

## Out of scope
- No README, CLI, CHANGELOG, version or CI changes.
- No further tests.

## Verification
Run the repo's gate from `.factory/testing.md`, from the repo root:
```
pip install -q -e ".[test]" && pytest
```
- The full suite must pass, including `TestCountVowels`.
- Run `python -c "from testbed_utils import count_vowels; print(count_vowels('Hello World'))"`. It must print `3`.
- If the install cannot complete (for example, there is no reachable package index), stop and report `environment: <what is missing>`.
- The build's verification is these local checks and nothing else. The build commits to the work branch only. It does not push, open a merge request or depend on CI.
