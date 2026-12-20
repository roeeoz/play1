# E2ECAP-1 — implementation log

## What was done
Built as planned, no departures:
- `src/testbed_utils/textutils.py`: added `_VOWELS = frozenset("aeiouAEIOU")` below `_SLUG_COLLAPSE_RE`, and `count_vowels(text: str) -> int` at the end of the module (with a `>>> count_vowels("Halo")` docstring example, like the module's other helpers).
- `tests/test_textutils.py`: `count_vowels` added to the import line; new `TestCountVowels` class with `test_empty` (`""` → 0), `test_halo` (`"Halo"` → 2) and `test_mixed_case` (`"AEIOU aeiou"` → 10, the story's "either case").

Only the ten letters `aeiouAEIOU` count: `y` and accented letters are not counted (plan decision; not pinned by tests).

## What was run
- `pip install -q -e ".[test]"` then `pytest` (repo root, in the turn's virtualenv): 181 passed.
- `python -m doctest src/testbed_utils/textutils.py`: the new docstring example passes.

## Not verified here
- No linter/formatter: the repo declares none and `ruff` is not installed in the pod.
