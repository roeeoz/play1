# Implementation log — e2e-tpr20261219 slug helper (story 34dbbd42)

## What was done
- Added `src/testbed_utils/tpr_slug.py` with `tpr_slug(text: str) -> str`, implemented as
  `"-".join(text.lower().split())`: lower-cases the text and joins its whitespace-separated
  words with hyphens. `""` (and whitespace-only input) gives `""`. Style follows
  `textutils.py` (module docstring, `from __future__ import annotations`, doctest examples).
- Added `tests/test_tpr_slug.py`: two words, single word, mixed/leading/trailing whitespace,
  punctuation kept as-is (documents that no stripping happens), empty string.
- Nothing else changed: no export from `testbed_utils/__init__.py`, no README / pyproject / CI changes.

## Departures from the plan
None.

## Verification
- In the turn's virtualenv (Python 3.12.15): `pip install -q -e ".[test]" && pytest` —
  183 passed (the 5 new tests plus the existing suite).
- `python -m doctest -v src/testbed_utils/tpr_slug.py` — 2 doctest examples passed.
- No linter or formatter is configured in this repository (`.factory/testing.md`), so none was run.
