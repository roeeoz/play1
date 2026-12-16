# Implementation log — 327ecedd: add a `count_vowels` helper

## What was done
- New `src/testbed_utils/vowels.py`: `count_vowels(text: str) -> int` counts the letters a, e, i, o, u in upper and lower case. Written in the style of `textutils.py` (module docstring, `from __future__ import annotations`, type hints, a doctest example). "y" and accented letters do not count.
- New `tests/test_vowels.py`: one test, `test_count_vowels_mixed_case` (`"Hello WORLD, AEIOU xyz"` gives 8, `""` gives 0). It imports through the installed package.
- Nothing else changed. `__init__.py` does not re-export the helper, as the plan says, because the story says "Nothing else".

Commit: `327ecedd: add count_vowels helper in testbed_utils.vowels with a test`, containing only those two files.

## Departures from the plan
None.

## Verification
Ran in the turn's virtualenv on Python 3.12:
- `pip install -q -e ".[test]" && pytest` (the gate in `.factory/testing.md`): **175 passed**, `tests/test_vowels.py` included.
- `python -m doctest src/testbed_utils/vowels.py`: the docstring example passes. pytest does not collect doctests from `src/`.
- The repository has no linter or formatter configured, so none was run.

## Not verified here
- CI (`.github/workflows/ci.yml`) on the merge request. Its result at the head commit is the authoritative one.
