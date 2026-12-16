# e2e-pe20261216 — add the `snake_case_pe` helper

## Context

The story asks for one small Python helper, `snake_case_pe(text)`, in a new file
`snake_case_pe.py` at the repository root, with a pytest file `test_snake_case_pe.py`
next to it. The helper lower-cases the text and joins its whitespace-separated words
with underscores. An empty string returns an empty string. The story says "Nothing else".

**Changes requested by the developer (depart from the story text):** hyphens and dots also
separate words. For example, `"Foo-Bar baz"` and `"Foo.Bar baz"` both give `"foo_bar_baz"`.
The developer asked for these in the Halo chat after the story was published, and the
steps below include both.

What I found in the checkout (`roeeoz/play1` at `c032df9`, branch
`halo/feat/7673360a-20261216-152357`):
- The repository root has no `.py` files today. `git grep snake` finds nothing, so there
  is no existing helper to reuse. The nearest one, `slugify` in
  `src/testbed_utils/textutils.py`, does something different (it joins with hyphens and
  strips punctuation).
- `pyproject.toml` uses a `src/` layout (`[tool.setuptools.packages.find] where = ["src"]`)
  and sets `[tool.pytest.ini_options] testpaths = ["tests"]`, `addopts = "-q"`.
- The canonical gate (`.factory/testing.md`, `.github/workflows/ci.yml`) is
  `pip install -e ".[test]"` followed by a bare `pytest` on Python 3.12.
- The layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`), rule 1, says
  Python source lives under `src/` and tests live under `tests/`.

## Two conflicts the approver should know about

The story names exact root-level paths and says "Nothing else". This plan follows the
story as written, which runs into two repository conventions:

1. **Layout gate PLAY-G1.** Both new files sit at the root, not under `src/` and `tests/`.
   The rule makes no exception for root files, so the MR gate will report a PLAY-G1
   blocker on each of them.
2. **The CI `pytest` will not collect the test.** `testpaths = ["tests"]` limits a bare
   `pytest` to `tests/`, so CI will not run `test_snake_case_pe.py`. Making CI run it
   would mean editing `pyproject.toml`, for example
   `testpaths = ["tests", "test_snake_case_pe.py"]`, and the story rules that out with
   "Nothing else". The plan therefore leaves `pyproject.toml` unchanged and runs the test
   explicitly (see Verification).

The platform never merges, so the person who merges the MR has to accept those blockers
and merge anyway. The repository does not name a separate owner for the gate. If they
would rather follow the repository's rules, there are two alternatives, and each one departs from the story:
(a) keep the root files and add the test to `testpaths`. This fixes conflict 2 only, and
    adds a change the story does not ask for.
(b) move the helper to `src/testbed_utils/` and the test to `tests/`. This fixes both, but
    it contradicts the story's paths, so it needs the story owner's agreement.
Neither is adopted unless the approver chooses it. Either one is a one-line or two-path
change to the steps below.

## Changes

1. **New `snake_case_pe.py`** at the repository root:

   ```python
   """snake_case_pe helper."""


   def snake_case_pe(text: str) -> str:
       """Lower-case *text* and join its words with underscores.

       Words are separated by whitespace, hyphens or dots.
       """
       return "_".join(text.lower().replace("-", " ").replace(".", " ").split())
   ```

   Each hyphen and each dot is first turned into a space. `str.split()` with no argument
   then splits on any run of whitespace (spaces, tabs, newlines) and drops whatever is at
   the start or end. So `""`, and input made only of whitespace, hyphens or dots, all
   return `""`. Runs such as `"a--b"`, `"a..b"` or `"a .- b"` give `"a_b"`, never double
   underscores. Separators at the start or end are dropped (`"-foo."` → `"foo"`). Every
   dot counts, including in numbers and abbreviations: `"v1.2"` gives `"v1_2"` and
   `"e.g. this"` gives `"e_g_this"`. Only the ASCII hyphen-minus `-` and the ASCII full
   stop `.` are added as separators. Underscores, other punctuation and Unicode dashes are
   left as they are, because nobody asked for more. The docstring has no `>>>` example, because pytest
   does not run doctests here.

2. **New `test_snake_case_pe.py`** at the repository root, next to the helper:

   ```python
   from snake_case_pe import snake_case_pe


   def test_lowercases_and_joins_words():
       assert snake_case_pe("Hello World") == "hello_world"

   def test_single_word():
       assert snake_case_pe("Hello") == "hello"

   def test_empty_string():
       assert snake_case_pe("") == ""

   def test_hyphens_separate_words():
       assert snake_case_pe("Foo-Bar baz") == "foo_bar_baz"

   def test_dots_separate_words():
       assert snake_case_pe("Foo.Bar baz") == "foo_bar_baz"
   ```

   What each test is based on:
   - `test_lowercases_and_joins_words`, `test_single_word`, `test_empty_string`: the story.
   - `test_hyphens_separate_words`, `test_dots_separate_words`: the developer's requests.
   Nothing else is tested, in keeping with the story's "Nothing else". The behaviour
   described under step 1 for runs of separators, separators at the start or end,
   separator-only input, tabs and newlines comes from `str.split()`. No test pins it
   down, because nobody specified it.

   The test can import the module because, with no `conftest.py`, pytest's default
   `prepend` import mode puts the test file's directory (the repository root) on
   `sys.path`. Checked in the checkout: the repository has no `conftest.py`, `pytest.ini`,
   `tox.ini` or `setup.cfg`, and `pyproject.toml` sets no `--import-mode`, `pythonpath` or
   `rootdir`, so nothing overrides that default.

## Out of scope

- No changes to `pyproject.toml`, `src/`, `tests/`, the README or CI.
- The helper is not packaged or exported.

## Verification

From the repository root:

```
pip install -q -e ".[test]" && pytest && pytest test_snake_case_pe.py
```

- A bare `pytest`, the canonical gate, must still pass unchanged.
- `pytest test_snake_case_pe.py` names the file explicitly, which overrides
  `testpaths`, and all 5 tests must pass.
- The CI run on the merge request happens later and does not include the new test
  (see conflict 2).
