## Summary

- Adds `title_words(text)` in the new module `src/testbed_utils/qa_s4a.py`: it uppercases the first character of each whitespace-separated word, keeps the rest of the word as it is, and joins the words with single spaces. Leading and trailing whitespace is dropped, and empty input returns `""`.
- Adds `tests/test_qa_s4a.py` with 11 pytest cases: basic input, collapsed whitespace, mixed case kept, apostrophes, words starting with a digit or punctuation, non-ASCII letters, empty and whitespace-only input.
- No other files changed.

## Build

- Followed `plan.md` as written. The plan's one stated departure stays: a word that starts with a digit or punctuation keeps its first character as it is (`"1st"` stays `"1st"`, `"'quoted'"` stays `"'quoted'"`). Nothing skips ahead to the first letter.
- Verified in the turn's virtualenv with `pip install -e ".[test]"`, then `pytest tests/test_qa_s4a.py` (11 passed). Ran the docstring doctest separately with `python -m doctest` (passed); pytest does not collect doctests here.
- Not run here: the full suite (it belongs to the later test step). No screenshots: this is a library function with no UI.
