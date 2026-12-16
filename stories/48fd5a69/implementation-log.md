# Implementation log — 48fd5a69: add a `count_vowels` helper

## What changed
- `src/testbed_utils/textutils.py`: added `count_vowels(text) -> int` at the end of the file, after `whisper`. It counts each character found in `"aeiouAEIOU"`. The text is not lower-cased first, so only the five ASCII vowels count, in either case. `y` and accented letters do not count, and an empty string gives `0`.
- `src/testbed_utils/__init__.py`: added `count_vowels` to the `textutils` import and put `"count_vowels"` first in `__all__`, which keeps the list alphabetical.
- `tests/test_textutils.py`: added `count_vowels` to the import and one test, `TestCountVowels.test_counts_upper_and_lower_case`. It checks that `"Hello WORLD, AEIOU aeiou!"` gives `13`.

I made no other changes and did not depart from the plan.

## What I ran (in the turn's virtualenv, from the repo root)
- `pip install -q -e ".[test]" && pytest`: 174 passed.
- `python -c "from testbed_utils import count_vowels; print(count_vowels('Hello World'))"`: printed `3`.

The repo has no linter or formatter configured (see `.factory/testing.md`), so none was run. CI on the merge request is the authoritative test result.

## Merge with `main` (conflict round)
`main` had added `reverse_text` to `textutils.py` and `TestReverseText` to `tests/test_textutils.py` at the same spot as this branch's additions, which caused the merge conflict. I resolved it by keeping both sides:
- `textutils.py` now has `reverse_text`, then `count_vowels`.
- The test import is now `count_vowels, reverse_text, shout, slugify, truncate, whisper, word_count`, and both test classes are kept.
- `main` does not export `reverse_text` from `testbed_utils/__init__.py`. That is unchanged here because it is outside this story's scope.

After the merge, `pip install -q -e ".[test]" && pytest` reported 175 passed, and `count_vowels('Hello World')` printed `3`.
