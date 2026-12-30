## Summary

- Adds `shout_slug(text: str) -> str` in `src/testbed_utils/qa_s3b.py`: it returns `make_slug(text)` (from `testbed_utils.qa_s3`, PLAY-406) in upper case, so `shout_slug("Hello World")` is `"HELLO-WORLD"`.
- Tests in `tests/test_qa_s3b.py`: the acceptance criterion as a literal, `shout_slug(x) == make_slug(x).upper()` for a few inputs, and the module's doctest.

## What was done

- Built as the plan says; no departures from the plan or the story.
- `shout_slug` delegates to `make_slug` and adds only the upper-casing (so the `"untitled"` fallback becomes `"UNTITLED"`). It is not exported from `testbed_utils/__init__.py`, like `make_slug`.

## Verification

- In the turn's virtualenv, after `pip install -e ".[test]"` (the repository's documented install): `pytest tests/test_qa_s3b.py tests/test_qa_s3.py` — 15 passed.
- The full suite was not run (left to the later steps). Nothing to screenshot: it is a library function with no UI.
