# Plan — e2e-openruns dedupe_words (story e331feca)

## Context
The story asks for one new helper in `testbed_utils.textutils`: `dedupe_words(text: str) -> str`.
It removes a word that repeats the word just before it, ignoring case, and keeps the first one.
The story also asks for small unit tests and nothing more.

## What is in the code today (checked)
- `src/testbed_utils/textutils.py` holds `slugify`, `truncate` and `word_count`, in that order. It already imports `re`. Each function has a docstring with a single `>>>` example.
- `word_count` returns `len(text.split())`, so a word is a run of non-whitespace characters.
- `tests/test_textutils.py` imports the three functions and has one class per function (`TestSlugify`, `TestTruncate`, `TestWordCount`).
- `.factory/testing.md` names `pytest` as the gate, after `pip install -e ".[test]"`. `pyproject.toml` defines the `test` extra (`pytest>=8`) and sets `testpaths = ["tests"]`. pytest does not run doctests here because `--doctest-modules` is not set.

## The change — repo `play1`
- `src/testbed_utils/textutils.py`: add `dedupe_words` after `word_count`. Its docstring follows the file's existing pattern, with one short `>>>` example. Add no new imports, because `re` is already imported. Change nothing else.
- `tests/test_textutils.py`: add `dedupe_words` to the existing import and add a `TestDedupeWords` class. All of the story's test coverage goes in this class.

## Decisions
- **What counts as a word:** a run of non-whitespace characters, the same as `word_count`.
- **Comparison:** compare each word with the word just before it in the input, using `str.casefold()`. A word that matches is dropped. The first word of a run is kept with its original case, so `"The the cat"` gives `"The cat"`.
- **Whitespace is preserved:** split with `re.split(r"(\s+)", text)` so the separators are kept. When a word is dropped, the whitespace just before it is dropped as well. All other text is returned exactly as it came in. For example, `"a  b\n"` is unchanged, and `"a  a b"` gives `"a b"`.
- **Punctuation stays part of the word:** `"the the,"` is not changed. The story does not ask for punctuation to be stripped.
- **Only side-by-side repeats are removed:** `"a b a"` is unchanged.

## Tests (`tests/test_textutils.py::TestDedupeWords`)
- A basic repeat: `"the the cat"` gives `"the cat"`.
- A mixed-case repeat keeps the first word's case: `"The THE the cat"` gives `"The cat"`.
- A repeat that is not next to the first word is kept: `"a b a"` is unchanged.
- Empty input: `""` gives `""`.
- No repeats: the input comes back exactly as given, including irregular whitespace (`"a  b\n"` gives `"a  b\n"`).

## Left out
- No changes to `README.md`, the CLIs, `__init__.py` or anything else, because the story says "Nothing else".
- The docstring example is not a separate test suite. pytest does not collect it, and it only follows the documentation style of the file.

## Departures from the story
None.

## Verification
From the repo root, run `pip install -e ".[test]" && pytest`. Every test must pass, including the new ones.
