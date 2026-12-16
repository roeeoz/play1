# SBA-3 — e2e-drill-argo: add a reverse helper

## Context

Story SBA-3 asks for a function `reverse_text(text)` in `testbed_utils/textutils.py`
that returns `text[::-1]`, with a test.

Checked in the checkout:
- The only `textutils.py` in the repo is `src/testbed_utils/textutils.py`
  (`git ls-files | grep textutils`). There is no root-level `testbed_utils/` directory.
  `pyproject.toml` sets `[tool.setuptools.packages.find] where = ["src"]`. So the module
  the story names, `testbed_utils.textutils`, is that file.
- No reverse helper exists anywhere in the repo (`git grep "reverse_text\|def reverse"`
  returns nothing).

**Departure from the story:** the story's path has no `src/` prefix. The function goes
into `src/testbed_utils/textutils.py`, the file behind the `testbed_utils.textutils` module.

## Changes

1. **`src/testbed_utils/textutils.py`**: append after `whisper`, the last function in
   the file. Most helpers there (`slugify`, `truncate`, `word_count`, `shout`) have a
   type-hinted signature and a docstring with a `>>>` example, so this follows the same
   style:

   ```python
   def reverse_text(text: str) -> str:
       """Return *text* with its characters in reverse order.

       >>> reverse_text("hello")
       'olleh'
       """
       return text[::-1]
   ```

   pytest does not run the `>>>` example: `[tool.pytest.ini_options]` sets only
   `addopts = "-q"` and does not set `--doctest-modules`. The example is documentation,
   like the ones on the other helpers, and is not a second test.

2. **`tests/test_textutils.py`**: the file starts with one import line
   (`from testbed_utils.textutils import shout, slugify, truncate, whisper, word_count`)
   and has one test class per function (`TestSlugify`, …, `TestWhisper`). Add
   `reverse_text` to that import and add one test:

   ```python
   class TestReverseText:
       def test_basic(self):
           assert reverse_text("hello") == "olleh"
   ```

## Out of scope

- Not exported from `src/testbed_utils/__init__.py`. The story does not ask for it,
  although the other textutils helpers are exported there.
- No README, CI or other file changes.

## Verification

From the repo root, run the local gate named in `.factory/testing.md`:

```
pip install -q -e ".[test]" && pytest
```

Everything must pass, including `TestReverseText::test_basic`. CI runs the same `pytest`
on the merge request after the platform pushes. That run is a later result, not a step
of this plan.
