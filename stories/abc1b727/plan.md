# abc1b727 — e2e-pe20261216: argo_case_pe helper

## Context

The story asks for one small Python helper, `argo_case_pe(text)`, in its own new file
`src/testbed_utils/argo_case_pe.py`, with pytest tests in `tests/test_argo_case_pe.py`.
The helper lower-cases the text and joins its whitespace-separated words with underscores;
an empty string gives an empty string. "Nothing else."

Checked in the checkout (`roeeoz/play1`, branch `halo/feat/abc1b727-20261216-203046`,
cut from `main` at `c032df9`):
- `src/testbed_utils/` is the installed package. `pyproject.toml` declares project
  `testbed-utils` with `[tool.setuptools.packages.find] where = ["src"]`,
  `[project.optional-dependencies] test = ["pytest>=8"]` and
  `[tool.pytest.ini_options] testpaths = ["tests"]`. So the new module imports as
  `testbed_utils.argo_case_pe` once the package is installed editable. The existing tests
  already import this way: `tests/test_textutils.py` starts with
  `from testbed_utils.textutils import ...`, and the repo has no `conftest.py` and no
  `sys.path` changes. The new test uses the same import pattern.
- Neither file exists yet; `git grep argo_case` finds nothing, so nothing to reuse.
- No `CLAUDE.md`/`AGENTS.md`/`.factory/memory/` in the repo. `.factory/testing.md` names
  the gate as `local-test-gate: pip install -q -e ".[test]" && pytest`. That matches
  `.github/workflows/ci.yml`, whose `test` job runs on every `pull_request` on Python 3.12
  with two steps: `pip install -e ".[test]"`, then `pytest`. Python 3.12 is available
  locally.
- Style of existing helpers (`src/testbed_utils/textutils.py`, `hello.py`): module
  docstring, `from __future__ import annotations`, type-hinted signature, docstring with a
  `>>>` example (pytest does not run doctests here — no `--doctest-modules`).

## Decisions / assumptions

- **"Whitespace-separated words"** = Python's `str.split()` with no argument: splits on any
  run of whitespace (spaces, tabs, newlines) and drops leading/trailing whitespace. So
  `"  Hello   World  "` → `"hello_world"`, and a whitespace-only string → `""`. This is the
  plain reading of the story and the conservative choice.
- **Lower-casing** uses `str.lower()` (not `casefold()`), the literal meaning of
  "lower-cases". Punctuation and other characters are kept as-is (no slugifying).
- **Beyond the story's text:** the story doesn't say what happens to runs of whitespace,
  leading or trailing whitespace, or tabs and newlines. The plan picks the `str.split()`
  behaviour above and pins it with one test (`test_collapses_and_strips_whitespace`), so
  the reading is written down and cannot change by accident. To drop this reading, delete
  that one test. The implementation stays the same either way.
- **Not exported** from `src/testbed_utils/__init__.py` and no README/CI changes — the
  story says "Nothing else" (same choice as the earlier SBA-3 story).

## Changes

1. **New `src/testbed_utils/argo_case_pe.py`**:

   ```python
   """argo_case_pe helper: lower-case text and join its words with underscores."""

   from __future__ import annotations


   def argo_case_pe(text: str) -> str:
       """Lower-case *text* and join its whitespace-separated words with underscores.

       >>> argo_case_pe("Hello World")
       'hello_world'
       """
       return "_".join(text.lower().split())
   ```

   (Empty string: `"".split()` is `[]`, and `"_".join([])` is `""`.)

2. **New `tests/test_argo_case_pe.py`**, one test class like `tests/test_textutils.py`:

   ```python
   from testbed_utils.argo_case_pe import argo_case_pe


   class TestArgoCasePe:
       def test_basic(self):
           assert argo_case_pe("Hello World") == "hello_world"

       def test_single_word(self):
           assert argo_case_pe("HELLO") == "hello"

       def test_collapses_and_strips_whitespace(self):
           assert argo_case_pe("  Foo \t Bar\nBaz  ") == "foo_bar_baz"

       def test_empty(self):
           assert argo_case_pe("") == ""
   ```

## Out of scope

No changes to `__init__.py`, README, `pyproject.toml`, CI, or any other file.

## Verification

From the repo root: `pip install -q -e ".[test]" && pytest`. The whole suite must pass,
and the output must show the four new tests in `tests/test_argo_case_pe.py` were collected
and passed. If the install fails, the build stops and reports it rather than working
around it, for example with `sys.path` changes. CI's `test` job runs the same two steps on
the merge request, and that run is the authoritative result.
