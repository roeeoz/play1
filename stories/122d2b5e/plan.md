# Plan — e2e-pe20261216: `slug_case_pe` helper

## Context
The story asks for one small Python helper, `slug_case_pe(text)`, in its own new
module in `roeeoz/play1`, with pytest tests. It lower-cases the text and joins
its whitespace-separated words with underscores; `""` gives `""`. Nothing else.

Repo: `/workspace/play1-79db628f23`, branch `halo/feat/122d2b5e-20261216-201544`
(target `main`). Package `testbed_utils` uses a `src/` layout, so tests import
through the installed package (`.factory/testing.md`). The gate is `pytest`
(`pip install -e ".[test]" && pytest`), with no linter or type checker.

## Changes (2 new files, nothing else)

1. **`src/testbed_utils/slug_case_pe.py`** (new). Style follows the existing
   helpers in `src/testbed_utils/textutils.py` (type hints, docstring). The
   docstring is plain, with no `>>>` example, so every check stays in the test
   file. pytest here runs with `addopts = "-q"` only and does not collect
   doctests either way:
   ```python
   """slug_case_pe helper."""


   def slug_case_pe(text: str) -> str:
       """Return *text* lower-cased, its whitespace-separated words joined by underscores."""
       return "_".join(text.lower().split())
   ```
   `str.split()` with no argument splits on runs of any whitespace and drops
   leading and trailing whitespace, so `""` (and whitespace-only input) gives `""`.

2. **`tests/test_slug_case_pe.py`** (new), importing
   `from testbed_utils.slug_case_pe import slug_case_pe`, with these cases:
   - `"Hello World"` → `"hello_world"`
   - mixed case and several words: `"Make IT Work"` → `"make_it_work"`
   - runs of whitespace, tabs and newlines, and leading/trailing space:
     `"  a \t b\nc  "` → `"a_b_c"`
   - a single word: `"Word"` → `"word"`
   - empty string: `""` → `""`

## Deliberately not done
- Not exported from `src/testbed_utils/__init__.py` and not added to `__all__`.
  The story says "in its own new file … Nothing else", so the public import is
  `testbed_utils.slug_case_pe.slug_case_pe`. (Earlier helpers live in
  `textutils.py` and are re-exported. Adding the export is a one-line follow-up
  if the developer wants it.)
- No README, CLI or pyproject changes. Punctuation is kept as-is (unlike
  `textutils.slugify`), because the story asks only for lower-casing and joining
  with underscores.

## Commit
One code commit on the work branch, with a message such as
`122d2b5e: add slug_case_pe helper with tests`, containing only the two files
above.

The work branch also carries the story's plan folder, `stories/122d2b5e/`
(`plan.md`, and the `implementation-log.md` the build session must keep). These
come from the factory process, not from the story, and they cannot be kept off
the branch. They will appear in the MR alongside the code, as
`stories/<key>/` did for earlier helpers (e.g. commit `c032df9`, SBA-3). This
departs from the story's "Nothing else" for the MR's file list, but not for the
code: the only change outside the plan folder is the two named files.

## Verification
From the repo root: `pip install -q -e ".[test]" && pytest`. The suite must pass,
including `tests/test_slug_case_pe.py`. Quick check:
`python -c "from testbed_utils.slug_case_pe import slug_case_pe as f; print(repr(f('A  b C')), repr(f('')))"`
should print `'a_b_c' ''`.
