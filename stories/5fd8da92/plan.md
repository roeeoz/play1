# Plan — e2e-halo188 build: `count_vowels(text)`

## Context
The story asks for `count_vowels(text)` in `src/testbed_utils/textutils.py`, returning how many vowels a text has, with tests. Repo `play1`, target branch `e2e-halo188`, work branch `halo/feat/5fd8da92-20261221-163057`. The repo gate (`.factory/testing.md`) is `pip install -e ".[test]" && pytest`. No linter or type checker is configured.

## The change (repo `play1`)
1. **`src/testbed_utils/textutils.py`**: append the function after `reverse_text`, in the module's existing style (type hints, a docstring with a doctest example):
   ```python
   _VOWELS = frozenset("aeiou")

   def count_vowels(text: str) -> int:
       """Count the vowels (a, e, i, o, u, case-insensitive) in *text*.

       >>> count_vowels("Hello World")
       3
       """
       return sum(1 for ch in text.lower() if ch in _VOWELS)
   ```
   Put the `_VOWELS` constant beside the other module-level constants (`_SLUG_STRIP_RE`, `_SLUG_COLLAPSE_RE`, which are already there). The module's existing functions (`slugify`, `truncate`, `word_count`, `shout`, `reverse_text`) all carry `>>>` examples in their docstrings, so the example follows the module's style. It is documentation only: the pytest config (`addopts = "-q"` in `pyproject.toml`) does not enable `--doctest-modules`, so the gate does not run it.
2. **`tests/test_textutils.py`**: add `count_vowels` to the existing import line, and add a `TestCountVowels` class in the file's style:
   - `test_basic`: `"hello world"` returns 3
   - `test_case_insensitive`: `"AEIOU aeiou"` returns 10
   - `test_no_vowels`: `"rhythm"` returns 0 (this also pins that `y` is not a vowel)
   - `test_empty`: `""` returns 0
   - `test_ignores_non_letters`: `"a1!e? "` returns 2

## Decisions (auto mode, recorded for the MR reviewer)
- **Vowels are the ASCII letters a, e, i, o, u, case-insensitive.** `y` is not counted. Accented letters (`é`, `ü`) are not counted either, and the function does no Unicode normalization. This is the simplest and most common reading of the story, and easy to widen later.
- **The signature is `count_vowels(text: str) -> int`.** The function is pure, with no validation beyond what Python does: a non-`str` argument raises naturally from `.lower()`.
- **Not exported from `testbed_utils/__init__.py`.** The story names only the module, and the most recent addition to the module (`reverse_text`) is not exported either. (Checked: `__init__.py` imports `shout, slugify, truncate, whisper, word_count` from `textutils`, not `reverse_text`.) The function is imported from `testbed_utils.textutils`.

## Left out
- No export in `__init__.py`, and no README or CLI changes. The story asks for neither.

## Departures from the story
- **Narrowed reading of "vowel":** only ASCII a/e/i/o/u count, so `count_vowels("café")` returns 1, not 2. The story doesn't define a vowel. This is the conservative choice and easy to widen later.

## Verification
From the `play1-79db628f23` checkout root:
- `pip install -q -e ".[test]" && pytest` must pass, including the new `TestCountVowels`. This is the repo's whole gate (`.factory/testing.md`).
