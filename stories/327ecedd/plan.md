# Plan — add a `count_vowels` helper

## Context
Story "e2e-roam-operator B add a count_vowels helper" (built-in tracker, no Jira key; plan folder `stories/327ecedd/`). Add one new module with `count_vowels(text)`, which counts the letters a, e, i, o, u in upper and lower case, plus one small test. The story says "Nothing else", so nothing outside these two files changes.

## Changes (repo `roeeoz/play1`, branch `halo/feat/327ecedd-20261216-131545`)

1. **New `src/testbed_utils/vowels.py`**, written like `src/testbed_utils/textutils.py` (a module docstring, `from __future__ import annotations`, type hints, a docstring with a doctest example):
   ```python
   _VOWELS = frozenset("aeiouAEIOU")

   def count_vowels(text: str) -> int:
       """Return how many of the letters a, e, i, o, u (any case) *text* has.

       >>> count_vowels("Hello World")
       3
       """
       return sum(1 for ch in text if ch in _VOWELS)
   ```
   - The doctest example does not add a second test: `pyproject.toml` has `addopts = "-q"` and `testpaths = ["tests"]`, with no `--doctest-modules` or `--doctest-glob`, so pytest never collects doctests from `src/`. `textutils.py` uses the same docstring style.
   - "y" does not count. Accented letters (e.g. "é") do not count either: the story names only the five plain letters.

2. **New `tests/test_vowels.py`**: one small test that imports through the installed package (`from testbed_utils.vowels import count_vowels`), the same way the other tests do:
   ```python
   def test_count_vowels_mixed_case():
       assert count_vowels("Hello WORLD, AEIOU xyz") == 8
       assert count_vowels("") == 0
   ```
   (Hello: e, o = 2; WORLD: O = 1; AEIOU = 5; xyz = 0; total 8.)

**Not changed:** `src/testbed_utils/__init__.py` (no re-export or `__all__` entry), README and docs. The story says "Nothing else". Other helpers are re-exported from `__init__.py`, but this story leaves that out on purpose.

## Commits
- `327ecedd: add count_vowels helper in testbed_utils.vowels with a test`, containing only the two files above.
- The build session also writes `stories/327ecedd/implementation-log.md`, the platform's required log, in a separate commit. That folder is the story's plan folder, which already holds this plan. It is the platform's record and not part of the code change: earlier stories do the same (for example `stories/SBA-3/` in commit c032df9). The code change on the branch is exactly the two files the story names.

## Verification
From the repo root, run the gate described in `.factory/testing.md`:
`pip install -q -e ".[test]" && pytest`. The whole suite must pass, including `tests/test_vowels.py`. CI (`.github/workflows/ci.yml`, job `test`) is the authoritative run.
