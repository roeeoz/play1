# Implementation log — e2e-halo188 build: `count_vowels(text)`

## What changed
- `src/testbed_utils/textutils.py`: added the `_VOWELS = frozenset("aeiou")` constant beside the existing module constants, and `count_vowels(text: str) -> int` after `reverse_text`, with a docstring and doctest example in the module's style.
- `tests/test_textutils.py`: imported `count_vowels` and added `TestCountVowels` (basic, case-insensitive, no vowels / `y` not counted, empty string, non-letters ignored).

Built as the plan says, with no departures from it.

## Behaviour (decided in the plan)
- Vowels are ASCII a, e, i, o, u, case-insensitive. `y` and accented letters (`é`, `ü`) are not counted, so `count_vowels("café") == 1`.
- Not exported from `testbed_utils/__init__.py`. Import it from `testbed_utils.textutils`.

## Verification
In the turn's virtualenv, from the repo root:
- `pip install -q -e ".[test]" && pytest`: 183 passed, including the 5 new tests.
- `pytest --doctest-modules src/testbed_utils/textutils.py`: 6 passed, including the new docstring example. The repo's gate does not run doctests, so this was an extra check.
- No linter, formatter or type checker is configured in this repo, so none was run.
