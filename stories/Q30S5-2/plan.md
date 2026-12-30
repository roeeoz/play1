# Plan — QA-20261230-S5 Z: `murmur` function for play1

## Context

The story asks for one small helper, `murmur(text)`, in roeeoz/play1. It returns the
text in lower case between two asterisks (`murmur("Hi") == "*hi*"`), and it needs a
test. The story touches no other repository. The branch
`halo/feat/q30s5-2-20261230-065133` sits on `qa-20261230/s5-base` (b6d0803), and the
merge request goes into that branch.

The story has no Jira ticket, epic, attachments or links, so there is nothing else to read.
play1 has no `CLAUDE.md` or `AGENTS.md`. Its `.factory/testing.md` says the gate is
`pip install -e ".[test]" && pytest`.

## The change (roeeoz/play1 only)

1. **Create `src/testbed_utils/qa_s5z.py`.** Model it on the sibling
   `src/testbed_utils/qa_s5.py` (`shout`): a module docstring,
   `from __future__ import annotations` and one function:
   ```python
   def murmur(text: str) -> str:
       """Return ``text`` in lower case between two ``*``.

       >>> murmur("Hi")
       '*hi*'
       """
       return "*" + text.lower() + "*"
   ```
2. **Create `tests/test_qa_s5z.py`.** Model it on `tests/test_qa_s5.py`: a
   `TestMurmur` class that imports `from testbed_utils.qa_s5z import murmur`.
   Cases:
   - `murmur("Hi") == "*hi*"` (the story's example)
   - mixed case with spaces: `"Hello World"` → `"*hello world*"`
   - empty string → `"**"`
   - text that is already lower case is only wrapped: `"quiet"` → `"*quiet*"`
   - existing asterisks are kept, and exactly one is added on each side: `"*a*"` → `"**a**"`
   - digits are kept: `"ABC123"` → `"*abc123*"`

## Decisions

- **Name and signature:** `murmur(text: str) -> str` in module `testbed_utils.qa_s5z`, as the story asks.
- **Lower-casing:** use `str.lower()`, not `casefold()`. The story says "lower case",
  and `shout` uses the matching `str.upper()`.
- **No input validation:** non-`str` input is not handled, the same as `shout`.

## Tests

`tests/test_qa_s5z.py`, listed above. The docstring example is for readers only: play1's pytest config (`testpaths = ["tests"]`, `addopts = "-q"`) does not use `--doctest-modules`, so the gate doesn't run it. `shout`'s docstring follows the same convention. The repository's `pytest` gate (`.factory/testing.md`)
runs it with the rest of the suite. Local check: `pip install -q -e ".[test]" && pytest tests/test_qa_s5z.py`.

## Left out

- `murmur` is **not** re-exported from `testbed_utils/__init__.py`. The story says
  "nothing else", and `qa_s5.shout` is not re-exported either.
- No README, docs or CI changes, and no changes to any other repository.
