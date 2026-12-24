## Summary

- `play1`: added `truncate_middle(text: str, width: int) -> str` to `src/testbed_utils/textutils.py`. Text longer than `width` keeps both ends with "…" (U+2026, one character) in the middle and comes out exactly `width` characters long. When the number of kept characters is odd, the start gets the extra one. Text that fits comes back unchanged.
- `tests/test_textutils.py`: new `TestTruncateMiddle`. It covers odd width (5 → `ab…ij`), even width (6 → `abc…ij`), widths below 3 (2 → `a…`, 1 → `…`, 0 → `""`), text that fits, the length being exactly `width` for every width from 0 to 9, and a negative width.
- Departure (approved in the plan): a negative width raises `ValueError("width must be non-negative")`, matching `truncate`. The story did not ask for this. The review flagged it (F-d86d53f0, a note). It is left in on purpose because the developer approved it with the plan. To keep strictly to the story, remove the `width < 0` check in `textutils.py` and `test_negative_width_raises`.
- Not exported from `testbed_utils/__init__.py`, and no docs change, because the story says "Nothing else".
- Verified: `pip install -e ".[test]"` then `pytest` gives 127 passed. The docstring example passes under `python -m doctest`. The repo has no linter or formatter.

## Log

- Built the plan as written: put `truncate_middle` after `truncate`, gave width 0 its own branch, and wrote the tail slice as `text[len(text) - tail:]` to avoid the `-0` pitfall.
- Ran it in the turn's virtualenv: `pip install -e ".[test]"`, `pytest` (127 passed), `python -m doctest src/testbed_utils/textutils.py` (passed).
- Removed the build leftovers (`__pycache__`, `*.egg-info`) from the checkout.

## Turn 2: review findings

- F-d86d53f0 (note): a negative width raises `ValueError`, which the story did not ask for. No code change. The approved plan lists this check under *Departures from the story* and keeps it to match `truncate` and to avoid the broken output the split formula gives for negative widths. Approving the plan approved the check, and dropping it now would override that decision. It stays for the person merging to confirm or remove: the check is in `src/testbed_utils/textutils.py` and its one test is `TestTruncateMiddle.test_negative_width_raises`.
