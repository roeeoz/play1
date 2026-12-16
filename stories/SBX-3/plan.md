# SBX-3 — add a `shout` helper to `testbed_utils`

## Context
Story SBX-3 (e2e drill A): add `shout(text)` to `src/testbed_utils`, returning the text in upper case followed by an exclamation mark, with exactly one unit test. "Nothing else": the diff stays as small as possible.

Repo: `roeeoz/play1`, work branch `halo/feat/sbx-3-20261216-112205`, target `main`.

## Changes

1. **`src/testbed_utils/textutils.py`**: this module holds the package's text helpers (`slugify`, `truncate`, `word_count`). Its docstring reads "canned Demerzel tasks add functions here". Append the following, in the module's style (type hints, docstring with a `>>>` example like its siblings):

   ```python
   def shout(text: str) -> str:
       """Return *text* upper-cased with an exclamation mark appended.

       >>> shout("hello")
       'HELLO!'
       """
       return text.upper() + "!"
   ```

   Pytest does not collect the docstring example as a test. `pyproject.toml`'s `[tool.pytest.ini_options]` sets only `testpaths = ["tests"]` and `addopts = "-q"`. There is no `--doctest-modules` there, no `pytest.ini`, `setup.cfg`, `tox.ini` or `conftest.py`, and CI runs a plain `pytest`. So `TestShout` stays the story's only test.

2. **`src/testbed_utils/__init__.py`**: the package re-exports every sibling helper (`from testbed_utils.textutils import slugify, truncate, word_count`, each listed in `__all__`). Match that so `from testbed_utils import shout` works:
   - change the import to `from testbed_utils.textutils import shout, slugify, truncate, word_count`
   - add `"shout"` to `__all__` in alphabetical order (after `"percentile"`, before `"slugify"`).

   The story asks to add `shout` "to src/testbed_utils", meaning the package. This line is how the package exposes its helpers, so it is part of the story and not extra scope.

3. **`tests/test_textutils.py`**: add `shout` to the existing `from testbed_utils.textutils import ...` line. Add one test class with a single test, following the file's `TestX` pattern:

   ```python
   class TestShout:
       def test_basic(self):
           assert shout("hello world") == "HELLO WORLD!"
   ```

## Not done (story says "Nothing else")
- No README, CLI or docs changes, and no extra edge-case tests (empty string, text already in upper case).

## Verification
`.factory/testing.md` declares the gate as `pip install -q -e ".[test]" && pytest`, run from the repo root. It names no linter, formatter, type checker or other setup. `.github/workflows/ci.yml`'s `test` job does the same on Python 3.12: `pip install -e ".[test]"`, then `pytest`.

```
pip install -q -e ".[test]" && pytest
```

Expect the full suite to pass, including `tests/test_textutils.py::TestShout::test_basic`. CI's run at the branch head is the authoritative result.
