## Summary
- `play1`: added `dedupe_words(text: str) -> str` to `src/testbed_utils/textutils.py` (after `word_count`). It drops a word that repeats the word just before it, compared with `casefold()`, keeps the first word as written, and leaves other whitespace exactly as it was (the dropped word's preceding whitespace goes with it).
- `tests/test_textutils.py`: new `TestDedupeWords` class with the five cases from the plan; import widened.
- No departures from the plan. Verified locally: `pip install -e ".[test]" && pytest` → 133 passed (a whitespace test added after review); the new docstring example passes under `python -m doctest`.

## Log
- Plan's note that `textutils.py` holds only `slugify`, `truncate`, `word_count` is slightly out of date (there is also `truncate_middle`); no effect, the function was added after `word_count` as planned.
- Ad-hoc checks: `"a  a b"` → `"a b"`, `" a a "` → `" a "`, `"a a\n"` → `"a\n"`, `"the the,"` unchanged, `"x X x"` → `"x"`.
- No linter/formatter configured in the repo (per `.factory/testing.md`).

## Turn 2 — review finding F-abf9b0fa
- Added `TestDedupeWords.test_whitespace_preserved_around_dropped_word`: `"a  a b"` → `"a b"`, `" a a\n"` → `" a\n"`, `"   "` → `"   "`.
- Checked it pins the `word and` guard: with the guard removed the new test fails; restored. Full suite: 133 passed.
