# SBX-4 — e2e-drill-b: add a `whisper` helper

## Context
The story asks for `whisper(text)` in `src/testbed_utils`. It returns the text in lower case with three dots (`...`) at the end. The story also asks for one unit test and nothing else.

What the repo already has (checked on the work branch):
- `src/testbed_utils/textutils.py` holds the package's string helpers: `slugify`, `truncate` and `word_count`. Its module docstring says new functions are added there: "canned Demerzel tasks add functions here".
- `src/testbed_utils/__init__.py` re-exports every helper (`from testbed_utils.textutils import slugify, truncate, word_count`) and lists each one in `__all__`.
- `pyproject.toml` sets pytest to `addopts = "-q"` and `testpaths = ["tests"]`. There is no `--doctest-modules`, so doctests are not collected.

## Changes (repo `roeeoz/play1`, branch `halo/feat/sbx-4-20261216-112218`)

1. **`src/testbed_utils/textutils.py`**: add after `word_count`:
   ```python
   def whisper(text: str) -> str:
       """Return *text* in lower case followed by three dots."""
       return text.lower() + "..."
   ```
   - The docstring has no `>>>` example, so the story's one unit test is the only test of `whisper`.
   - The dots are always appended, including to empty text or text that already ends in dots.

2. **`src/testbed_utils/__init__.py`**: re-export it, the same way as the other helpers:
   - Extend the `textutils` import to `slugify, truncate, whisper, word_count`.
   - Add `"whisper"` to `__all__`, keeping the list in alphabetical order.

   This makes `from testbed_utils import whisper` work, which is how the package exposes everything "in" `src/testbed_utils`. Leaving the export out would make `whisper` the only helper that is not exposed. This is the one addition beyond the story's literal "Nothing else", and it is made deliberately.

3. **`tests/test_textutils.py`**:
   - Extend the existing import to `from testbed_utils.textutils import slugify, truncate, whisper, word_count`.
   - Add exactly one test:
   ```python
   class TestWhisper:
       def test_lowercases_and_appends_dots(self):
           assert whisper("Hello WORLD") == "hello world..."
   ```

## Out of scope
- No README, CLI, CHANGELOG or other changes.
- No further tests.

## Verification
Run the repo's named gate from `.factory/testing.md` locally, from the repo root:
```
pip install -q -e ".[test]" && pytest
```
- The full suite must pass, including `TestWhisper`.
- Run `python -c "from testbed_utils import whisper; print(whisper('Hi'))"`. It must print `hi...`.
- If the install cannot complete (for example, no reachable package index), stop and report `environment: <what is missing>`. Do not work around it.
- The CI `test` job in `.github/workflows/ci.yml` then runs the same gate on the merge request.
