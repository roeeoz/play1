# Plan — e2e-openruns title_case

## Context
The story asks for one new helper, `title_case(text: str) -> str`, in
`src/testbed_utils/textutils.py`. It upper-cases the first letter of each word
and leaves every other character as it is. The story also asks for one small
unit test, and nothing else.

## The change (repo `play1`, branch `halo/feat/1eba318e-20261224-105452`)

1. **`src/testbed_utils/textutils.py`**: add `title_case` after `word_count`.
   Write it like the module's three existing helpers (`slugify`, `truncate`,
   `word_count`), which all have type hints and a short docstring with one
   `>>>` example:
   ```python
   _WORD_START_RE = re.compile(r"(?<!\S)\S")

   def title_case(text: str) -> str:
       """Upper-case the first character of each whitespace-separated word.

       The rest of each word, and all whitespace, is left unchanged.

       >>> title_case("hello wORLD  foo")
       'Hello WORLD  Foo'
       """
       return _WORD_START_RE.sub(lambda m: m.group().upper(), text)
   ```
   Put the regex next to the module's existing precompiled patterns
   (`_SLUG_STRIP_RE` and `_SLUG_COLLAPSE_RE`, at the top of the file). `re` is
   already imported.

2. **`tests/test_textutils.py`**: add `title_case` to the import and add one
   small test:
   ```python
   class TestTitleCase:
       def test_capitalizes_first_letter_keeps_rest(self):
           assert title_case("hello wORLD  it's") == "Hello WORLD  It's"
   ```

## Decisions
- **How the story's "first letter of each word" is read:** the plan upper-cases
  the **first character of each whitespace-delimited word**. A word is a run of
  non-whitespace characters, the same definition `word_count` uses
  (`str.split()`). The developer ruled on the two points below. Treating only
  whitespace as a word break is the plan's own reading, which follows from the
  hyphen ruling: other joiners such as `/` or `.` do not start a new word
  either, so `"foo/bar"` becomes `"Foo/bar"`. As a result:
  - A word that starts with a non-letter is unchanged: `"(hi"`, `"'tis"` and
    `"2nd"` stay as they are. The other reading, the first *letter*, would turn
    `"2nd"` into `"2Nd"` and `"'tis"` into `"'Tis"`.
  - A hyphen does not start a new word: `"foo-bar"` becomes `"Foo-bar"`. The
    developer confirmed this: hyphenated parts are kept as one word.
- **The code does not use `str.title()` or `str.capitalize()`.** Both
  lower-case the rest of the word, which the story rules out ("leaves the
  rest"). `str.title()` also treats an apostrophe as a word break, so
  `it's` would become `It'S`.
- **Whitespace is kept exactly as it is**, so the code does not use
  split/join, which would collapse runs of spaces.

## Tests / verification
- `pip install -e ".[test]" && pytest` from the repo root. This is the
  repository's only gate, per `.factory/testing.md`.
- Check that the docstring example is not run as a test: in the output of
  `pytest --collect-only -q`, the only new item should be
  `tests/test_textutils.py::TestTitleCase::test_capitalizes_first_letter_keeps_rest`,
  and no item should come from `textutils.py`. If one does, remove the `>>>`
  line from the docstring.

## Left out
- No README, CLI or `__init__` export changes. The story says "Nothing else",
  and the other textutils helpers are not re-exported either.
- Only one test, as the story asks. The docstring's `>>>` example is not
  collected as a second test, for three reasons:
  - The pytest config in `pyproject.toml` is `addopts = "-q"`, without
    `--doctest-modules`.
  - The repo has no `tox.ini`, `setup.cfg`, `pytest.ini` or `conftest.py`.
  - Only `tests/test_numutils.py` and `tests/test_hello.py` run doctests, and
    only on their own modules, never on `textutils`.

## Where the plan departs from the story
- **The story says "first letter"; the plan upper-cases the first character.**
  The difference shows only for words that start with punctuation or a digit:
  `"(hi"` stays as it is, where the literal "first letter" reading gives
  `"(Hi"`. The reason: that literal reading would also turn `"2nd"` into
  `"2Nd"`. The developer chose this reading: words that start with
  punctuation or a digit are left unchanged.
