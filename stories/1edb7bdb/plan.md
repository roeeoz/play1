# Plan — QA-20261230-S4-B: `slug_words(text)`

## Context
The story asks for one new helper, `slug_words(text)`, in a new module
`src/testbed_utils/qa_s4b.py`, which lower-cases a text and joins its words
with hyphens, plus tests in `tests/test_qa_s4b.py`. "Nothing else." There is
no Jira ticket, so there is no linked epic, attachment or web link to read.

Repository: `play1-79db628f23`. The checkout's HEAD (`0cf15e6`) is the same
commit as the merge-request target `qa-20261230/s4-base`, and neither file
exists there yet. The repo has no CLAUDE.md or AGENTS.md. `.factory/testing.md`
names `pytest` as the only gate, run after `pip install -e ".[test]"` because
the package uses a `src/` layout. Tests import from the installed package and
there is no `conftest.py`.

## The change (play1-79db628f23)
1. **Create `src/testbed_utils/qa_s4b.py`.** It gets a module docstring,
   `from __future__ import annotations` (as `textutils.py` has) and one function:
   ```python
   def slug_words(text: str) -> str:
       """Lower-case *text* and join its words with hyphens.

       Words are separated by whitespace or underscores.
       """
       return "-".join(text.lower().replace("_", " ").split())
   ```
   There is no doctest example: `pyproject.toml` sets `testpaths = ["tests"]`
   and does not use `--doctest-modules`, so nothing would run it.
2. **Create `tests/test_qa_s4b.py`.** It imports with
   `from testbed_utils.qa_s4b import slug_words` and covers:
   - a basic case: `"Hello World"` gives `"hello-world"`
   - mixed case: `"HeLLo WoRLD"` gives `"hello-world"`
   - runs of spaces, tabs and newlines, plus leading and trailing whitespace: `"  a \t b\n c  "` gives `"a-b-c"`
   - a single word: `"Word"` gives `"word"`
   - empty or whitespace-only input: `""` and `"   "` both give `""`
   - punctuation and hyphens are kept as they are: `"Hello, World!"` gives `"hello,-world!"`
   - underscores separate words: `"Snake_Case_Name"` gives `"snake-case-name"`,
     mixed and repeated separators `"a__b _c"` give `"a-b-c"`, and
     underscores at the ends or on their own (`"_x_"` and `"__"`) give `"x"`
     and `""`

If either file already exists when you build, do not overwrite it or merge
into it: stop and report back.

## Decisions
- **What counts as a word:** a run of characters that are neither whitespace
  nor underscores. Underscores are first turned into spaces, then the text is
  split with `str.split()`, so runs of mixed separators collapse into one
  hyphen and separators at either end are dropped. The developer asked for
  underscores to separate words. Punctuation, accents and hyphens already in
  the text are kept. The punctuation test makes this reading binding. The
  story's author could have meant alphanumeric words (`"hello-world"`), so the
  merge request description should state this reading.
- **No reuse of `textutils.slugify`:** that function also removes punctuation
  and accents and collapses hyphens, which is more than the story asks for.
  `slug_words` is a separate function with narrower behaviour.
- **Interface:** `slug_words(text: str) -> str` takes one argument and has no
  options.

## Tests
`tests/test_qa_s4b.py` as above. The `pytest` gate described in
`.factory/testing.md` runs after the build. To check locally:
`pip install -q -e ".[test]" && pytest tests/test_qa_s4b.py`.

## Left out
- `slug_words` is not exported from `testbed_utils/__init__.py`, and the
  README, `textutils.py` and CI are not changed, because the story says
  "Nothing else."
- No Unicode or ASCII normalisation and no punctuation removal, because the
  story does not ask for them.

## Departures from the story
- Underscores also separate words, which the story does not say. The developer
  asked for this, together with a test for it.
