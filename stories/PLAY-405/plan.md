# PLAY-405 — QA-20261230-S3 B: shout a slug

## Context
Story PLAY-405 asks for `shout_slug(text: str) -> str`, which returns `make_slug(text)` in upper case.
There is no epic and there are no web links. The story is blocked by PLAY-406 ("make a slug"), which is
Done: `make_slug` is in `src/testbed_utils/qa_s3.py` on this branch (commit 710449c).

## The change — repository `play1-79db628f23`
- **Create `src/testbed_utils/qa_s3b.py`.** It needs a module docstring, `from __future__ import annotations`,
  `from testbed_utils.qa_s3 import make_slug`, and
  `def shout_slug(text: str) -> str: return make_slug(text).upper()`.
  Its docstring includes a doctest: `>>> shout_slug("Hello World")` → `'HELLO-WORLD'`.
- **Create `tests/test_qa_s3b.py`.** Follow `tests/test_qa_s3.py`: a parametrized `test_shout_slug` and a
  `test_doctests_pass` that runs `doctest.testmod(qa_s3b)`.

## Decisions
- `shout_slug` calls `make_slug` and does not copy its rules, so the two can't drift apart. Because of that,
  `make_slug` handles all slug rules, including the 20-character cut and the `"untitled"` fallback.
  The fallback becomes `"UNTITLED"`.
- `shout_slug` is not exported from `testbed_utils/__init__.py`. `make_slug` (qa_s3) isn't exported either.

## Tests (`tests/test_qa_s3b.py`)
- `"Hello World"` → `"HELLO-WORLD"`. This is the acceptance criterion, written as a literal.
- `shout_slug(x) == make_slug(x).upper()` for a few inputs: `"Salt & Pepper"`, `"!!!"` and
  `"The quick brown fox jumps over the lazy dog"`. Comparing against `make_slug` rather than hard-coded
  strings means these tests check only what `shout_slug` adds. A later change to `make_slug`'s rules
  won't break them.
- The module's doctest passes. The story didn't ask for this; it follows `test_qa_s3.py`.

The repository's gate (`pytest`, see `.factory/testing.md`) runs these.

## Left out
- No changes to `make_slug` or `textutils.shout`/`slugify`.
- No CLI and no package export.
