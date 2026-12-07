# Plan — Q7BS2-2: add `qa_s2_double(n)` to testbed_utils

## Context
The story asks for a tiny helper `qa_s2_double(n)` returning `n * 2` in a new module
`src/testbed_utils/qa_s2.py`, with a pytest test in `tests/test_qa_s2.py`.
Nothing else in the library may change, in particular not `web/`.
Repo: `roeeoz/play1`, work branch `halo/feat/q7bs2-2-20261207-193114`, target `qa-20261207b-s2-base`.

The repo has no CLAUDE.md / AGENTS.md / `.factory/memory/`. The layout follows the existing modules
(e.g. `src/testbed_utils/s3_greeting.py`, `tests/test_s3_greeting.py`). The package lives under `src/`
and is installed with `pip install -e .[test]`. `pyproject.toml` sets `testpaths = ["tests"]` and
`addopts = "-q"`, with no doctest collection.

## Changes (exactly two new files; kept to what the story asks)

1. **`src/testbed_utils/qa_s2.py`** (new)
   ```python
   """Tiny QA helper for testbed_utils."""


   def qa_s2_double(n):
       """Return ``n * 2``."""
       return n * 2
   ```
   - Plain docstring, no doctest example.
   - No type hints and no input checks. The story only says "returning `n * 2`" and does not
     promise anything about which types are supported.
   - Do **not** edit `src/testbed_utils/__init__.py`, so nothing is re-exported. The acceptance
     criterion imports from `testbed_utils.qa_s2`.

2. **`tests/test_qa_s2.py`** (new)
   ```python
   from testbed_utils.qa_s2 import qa_s2_double


   def test_qa_s2_double_three():
       assert qa_s2_double(3) == 6
   ```
   This is exactly the acceptance criterion. No extra cases are added.

## Out of scope / not touched
`web/`, `__init__.py`, `pyproject.toml`, README, CI (`.github/workflows/ci.yml`), other tests.
Do not create a `CI_FAIL` file at the repo root, because that file turns CI red by design.

## Known departure: the story's plan folder is also on the branch
The criterion "Nothing outside `src/testbed_utils/qa_s2.py` and `tests/test_qa_s2.py` changes" will
**not hold literally** for the merge request. The platform commits this story's records to
`stories/Q7BS2-2/` on this same work branch: `plan.md` before the build and `implementation-log.md`
during it. The build cannot keep them off the branch. This repo already works this way: the target
branch holds earlier stories' folders (e.g. `stories/QA30S4-2/`, merged via #231).
- The build adds **no other** file beyond the two above and the platform's `stories/Q7BS2-2/` records.
- If the story owner wants the merge to contain only the two code files, the person merging can drop
  `stories/Q7BS2-2/` from the MR before merging. This is the merger's call, and it is easy to undo.
  The MR description must state this plainly.

## Verification
```bash
cd /workspace/play1-79db628f23
pip install -e '.[test]'          # if not already installed
python -m pytest tests/test_qa_s2.py
python -m pytest                   # full suite stays green
python -c "from testbed_utils.qa_s2 import qa_s2_double; assert qa_s2_double(3) == 6"
git diff --stat qa-20261207b-s2-base   # full diff: expect the two new files + stories/Q7BS2-2/ only
```
Check the full, unfiltered diff. Any file outside the two code files and `stories/Q7BS2-2/` is a
defect to fix before finishing. No formatter or linter is configured in the repo, so keep PEP 8
style by hand.
