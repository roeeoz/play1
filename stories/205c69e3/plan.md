# Plan — QA-20261230-S4-A title case

## Context
The story asks for one new helper, `title_words(text)`, in a new module
`src/testbed_utils/qa_s4a.py`, plus its tests. It is not on Jira and links no
ticket, epic, attachment or web link, so the story text is the only source of
requirements. Repository: `play1-79db628f23`. The merge request goes into
`qa-20261230/s4-base`, which is currently the same commit as `main` (0cf15e6).
Neither file exists there yet.

The repository has no `CLAUDE.md` or `AGENTS.md`. Its conventions follow
`src/testbed_utils/textutils.py`: `from __future__ import annotations`, typed
signatures, and docstrings with doctest examples. Tests are plain pytest
classes that import from the installed package.

## The change (repo `play1-79db628f23`)
- **Create `src/testbed_utils/qa_s4a.py`**: a module docstring and one function:
  ```python
  def title_words(text: str) -> str:
      return " ".join(w[:1].upper() + w[1:] for w in text.split())
  ```
  Give it a docstring with a doctest, e.g. `title_words("hello  world")` → `'Hello World'`.
- **Create `tests/test_qa_s4a.py`**: import with `from testbed_utils.qa_s4a import title_words`. It needs no `conftest.py` and no `sys.path` changes.

## Decisions (the story left these open)
- **What counts as a word:** a run of non-whitespace, using `str.split()` with no argument. Runs of spaces, tabs or newlines become one space, and leading and trailing whitespace is dropped. This matches "joins the words with single spaces" and the existing `word_count`.
- **Only the first letter changes:** the rest of each word stays as it is (`"hELLO"` → `"HELLO"`, `"McDonald"` stays `"McDonald"`). The story only asks to capitalise the first letter. `str.title()` and `str.capitalize()` would also lowercase the rest, and `str.title()` splits on apostrophes (`"don't"` → `"Don'T"`). So neither is used.
- **The first character is uppercased as it is:** if a word starts with a digit or punctuation (`"1st"`, `"'quoted'"`), it stays unchanged. The code does not skip ahead to find a letter. Skipping ahead would turn `"1st"` into `"1St"`. This is listed under Departures.
- **Uppercase, not titlecase:** the first character goes through `str.upper()`. In rare Unicode cases this differs from titlecase: `"ßeta"` → `"SSeta"` and `"ǆ"` → `"Ǆ"`, where titlecase gives `"ǅ"`. This is a known choice and no test covers it.
- **Empty or whitespace-only input** returns `""`.

## Tests (`tests/test_qa_s4a.py`)
One `TestTitleWords` class with these cases:
- `"hello world"` → `"Hello World"`
- `"hello  world"` → `"Hello World"` (the docstring example; pytest is configured with `-q` only, without `--doctest-modules`, so doctests do not run)
- `"  hello   big\tworld\n"` → `"Hello Big World"` (whitespace collapsed and trimmed)
- `"hELLO wORLD"` → `"HELLO WORLD"` (the rest of each word is kept)
- `"don't stop"` → `"Don't Stop"`
- `"1st place"` → `"1st Place"`
- `"'quoted' text"` → `"'quoted' Text"` (pins the first-character rule)
- `"élan vital"` → `"Élan Vital"`
- `""` → `""` and `"   "` → `""`
- `"Already Title"` stays the same

The repository's gate (`pytest`, per `.factory/testing.md`) runs these after the build.

## Left out
- No changes to `textutils.py`, `__init__.py`, README, CLI or entry points. The story says "Nothing else".
- No special rules for small words ("of", "the"), hyphenated parts or acronyms.

## Departures from the story
- The story says "the first letter". The plan changes the first character of each word, so a word that starts with a digit or punctuation keeps its first letter lowercase (`"'quoted'"` stays as it is). Reason: skipping ahead to the first letter would give `"1St"`, and the rule is simpler to predict.

## Verification
`pip install -q -e ".[test]" && pytest tests/test_qa_s4a.py`, then the full `pytest`.
