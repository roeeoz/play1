# Plan — QA-20261230-S4-B: `slug_words(text)`

## Context
The story asks for one new helper, `slug_words(text)`, in
`src/testbed_utils/qa_s4b.py`, which lower-cases a text and joins its words
with hyphens, plus tests in `tests/test_qa_s4b.py`. "Nothing else."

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

       Words are separated by whitespace, underscores or hyphens, so the
       result never has repeated hyphens or a hyphen at either end.
       """
       return "-".join(text.lower().replace("_", " ").replace("-", " ").split())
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
   - punctuation is kept as it is: `"Hello, World!"` gives `"hello,-world!"`
   - underscores separate words: `"Snake_Case_Name"` gives `"snake-case-name"`,
     mixed and repeated separators `"a__b _c"` give `"a-b-c"`, and
     underscores at the ends or on their own (`"_x_"` and `"__"`) give `"x"`
     and `""`
   - hyphens at the ends are removed: `"-Hello World-"` gives `"hello-world"`,
     `"--x--"` and `"- x -"` give `"x"`, and `"-"` gives `""`
   - hyphens separate words and runs collapse: `"a-b"` gives `"a-b"`, and
     `"a - b"`, `"a--b"` and `"a_-_b"` all give `"a-b"`

If either file already exists when you build, do not overwrite it or merge
into it: stop and report back. This is the planner's own safety stop, not asked
for: neither file exists at `0cf15e6`, so it only matters if one appears
before the build.

## Decisions
- **What counts as a word:** a run of characters that are not whitespace,
  underscores or hyphens. Underscores and hyphens are first turned into
  spaces, then the text is split with `str.split()`, so any run of mixed
  separators becomes one hyphen. Other punctuation and accents are kept, so
  `"Hello, World!"` gives `"hello,-world!"`. The developer chose this: the
  option picked was "Hyphens separate words too", which stated that
  punctuation like "," and "!" is still kept. The merge request description
  should state this.
- **Removing hyphens at the ends:** every hyphen at either end is removed
  (the developer confirmed "all of them", so `"--x--"` gives `"x"`). Because
  hyphens are separators, this follows from the split and no separate
  `.strip("-")` is needed. The tests check it directly.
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
- No Unicode or ASCII normalisation and no removal of punctuation other than
  hyphens, because neither the story nor the developer asks for them.

## Departures from the story
- Underscores also separate words, which the story does not say. The developer
  asked for this, together with a test for it.
- Hyphens at the start and end of the result are removed, which the story does
  not say. The developer asked for this, together with a test for it.
- Hyphens in the text also separate words, so runs of hyphens collapse, which
  the story does not say. The developer chose this.
