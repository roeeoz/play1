# SBX-6 — e2e-drill-d: add a `swapcase` helper

## Context
The story asks for `swapcase(text)` in `testbed_utils/textutils.py`. It returns `text.swapcase()` and comes with a test.

What the repo has (checked on the work branch `halo/feat/sbx-6-20261216-114656`, at `56960d9`):
- **Path.** The story's `testbed_utils/textutils.py` is `src/testbed_utils/textutils.py`.
  - `pyproject.toml` sets `[tool.setuptools.packages.find] where = ["src"]`.
  - There is no top-level `testbed_utils/` directory, and `src/testbed_utils/textutils.py` is the only `textutils` file in the repo.
  - It already holds `slugify`, `truncate`, `word_count`, `shout` and `whisper`.
- **Exports.** `src/testbed_utils/__init__.py` re-exports all five of those helpers: `from testbed_utils.textutils import shout, slugify, truncate, whisper, word_count`. Each one is also listed in `__all__`, in alphabetical order.
  - The commits for SBX-3 (`shout`, `e48ad32`) and SBX-4 (`whisper`, `56960d9`) each edited `__init__.py` this way.
- **Tests.** `tests/test_textutils.py` has one test class per helper.
- **Gate.** `.factory/testing.md` names it: `pip install -q -e ".[test]" && pytest`.
- The project has no `swapcase` yet.

## Changes (repo `roeeoz/play1`)

1. **`src/testbed_utils/textutils.py`**: append after `whisper`:
   ```python
   def swapcase(text: str) -> str:
       """Return *text* with upper-case letters lowered and lower-case letters raised."""
       return text.swapcase()
   ```

2. **`tests/test_textutils.py`**:
   - Add `swapcase` to the existing `from testbed_utils.textutils import ...` line.
   - Add:
   ```python
   class TestSwapcase:
       def test_swaps_case(self):
           assert swapcase("Hello World 123") == "hELLO wORLD 123"
   ```

3. **`src/testbed_utils/__init__.py`**: re-export the new helper.
   - Add `swapcase` to the `textutils` import, in alphabetical order: `shout, slugify, swapcase, truncate, whisper, word_count`.
   - Add `"swapcase"` to `__all__` between `"slugify"` and `"truncate"`.
   - **This goes beyond the story**, which names only `textutils.py` and a test. It keeps `swapcase` exported like every other text helper, so `from testbed_utils import swapcase` works.
   - If the developer prefers the story's literal scope, drop this step. Steps 1–2 and the gate are unaffected, because the test imports from `testbed_utils.textutils`.

## Out of scope
No README, CLI or other changes.

## Verification
From the repo root, run:
```
pip install -q -e ".[test]" && pytest
```
- The full suite must pass, including `TestSwapcase`.
- Run `python -c "from testbed_utils.textutils import swapcase; print(swapcase('aB'))"`. It must print `Ab`.
- If step 3 is kept, also run `python -c "from testbed_utils import swapcase"`.
- If the install cannot complete, stop and report `environment: <what is missing>`.
- CI's `test` job in `.github/workflows/ci.yml` runs the same gate on the merge request.

## Note
Another open story's branch, SBX-5, adds a helper at the same places in these files. If it merges to `main` first, this branch may need a rebase. In that case, keep both helpers.
