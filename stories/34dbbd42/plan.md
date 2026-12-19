# Plan — e2e-tpr20261219 slug helper (story 34dbbd42)

## Context
The story asks for one small Python helper, `tpr_slug(text)`, in its own new module
`src/testbed_utils/tpr_slug.py`, with pytest tests in `tests/test_tpr_slug.py`.
Behaviour: lower-case the text and join its whitespace-separated words with hyphens;
`""` → `""`. "Nothing else" — so no other files change.

Repo: `roeeoz/play1`, branch `halo/feat/34dbbd42-20261219-162007`, target `main`.
Package uses a `src/` layout; tests import through the installed package
(`.factory/testing.md`: gate is `pip install -e ".[test]" && pytest`).

## Approach
1. **Create `src/testbed_utils/tpr_slug.py`** (style mirrors `src/testbed_utils/textutils.py`:
   module docstring, `from __future__ import annotations`, typed function with doctest-style docstring):
   ```python
   def tpr_slug(text: str) -> str:
       return "-".join(text.lower().split())
   ```
   `str.split()` with no argument splits on any run of whitespace and drops leading/trailing
   whitespace, so `""` (and whitespace-only input) yields `""`. No punctuation stripping or
   ASCII folding — that is what the existing `slugify` in `textutils.py` does, and the story
   asks for nothing beyond lower-case + hyphen-join.
2. **Create `tests/test_tpr_slug.py`**, importing `from testbed_utils.tpr_slug import tpr_slug`
   (direct module import, since the package `__init__` is not touched). Cases:
   - `"Hello World"` → `"hello-world"`
   - single word `"Hello"` → `"hello"`
   - multiple/mixed whitespace `"  A \t b\n  C  "` → `"a-b-c"`
   - punctuation kept as-is `"Hello, World!"` → `"hello,-world!"` (documents the scope)
   - empty string `""` → `""`

## Deliberately not done (story says "Nothing else")
- No export from `src/testbed_utils/__init__.py`, no README / pyproject / CI changes.

## Verification
From the repo root: `pip install -q -e ".[test]" && pytest` — the new tests pass and the
existing suite stays green. CI (`.github/workflows/ci.yml` `test` job) runs the same on the MR.
