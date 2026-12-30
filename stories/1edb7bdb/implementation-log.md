## Summary

- Adds `slug_words(text)` in `src/testbed_utils/qa_s4b.py`: lower-cases the text and joins its words with hyphens.
- Words are runs of characters other than whitespace, underscores and hyphens (developer's choice in planning), so separator runs collapse to one hyphen and no hyphen is left at either end. Other punctuation is kept: `"Hello, World!"` → `"hello,-world!"`.
- Tests in `tests/test_qa_s4b.py` (19 cases). Nothing else changed: no export from `__init__.py`, no README/CI changes.

## Build

- Built as the plan says; no departures from the plan. The plan's departures from the story (underscores and hyphens as separators, hyphens trimmed at the ends) were the developer's choices during planning.
- Neither file existed before the build, so the plan's safety stop did not apply.

## Verification

- `pip install -e ".[test]"` in the turn's virtualenv, then `pytest tests/test_qa_s4b.py`: 19 passed.
- Full suite not run (left to the later steps). Library function only, so no screenshots.
