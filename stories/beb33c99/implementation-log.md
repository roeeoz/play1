## Summary

- Adds the module `src/testbed_utils/qa_s5y.py` with `whisper(text)`, which returns the text in lower case with `...` appended (an empty text gives `...`; whitespace is kept as given). The base branch already had this function in `testbed_utils.textutils` (exported as `testbed_utils.whisper`), so `qa_s5y` re-exports it rather than adding a second copy.
- Adds `tests/test_qa_s5y.py` with 5 cases: mixed case, empty text, text already in lower case, characters that have no case, and a check that it is the same function as `textutils.whisper`.
- Nothing else changes: no export from `__init__.py`, no CLI, no docs, and no change to `qa-20261203-untrusted`.
- **CI does not run on this merge request.** `.github/workflows/ci.yml` only triggers for `main` and `develop`, and this merge request targets `qa-20261230/s5-base`. A missing CI result is not a pass. The local runs below are the evidence.

## Build log

- Departure from the plan: the plan had `qa_s5y` define its own `whisper`, but an identical `whisper` already existed in `src/testbed_utils/textutils.py` (tested in `tests/test_textutils.py`), which the plan did not mention. After review (round 1), `qa_s5y` now re-exports that function so there is one implementation, and a test asserts the two names are the same object.
- Verified in the turn's virtualenv after `pip install -e ".[test]"`:
  - `pytest tests/test_qa_s5y.py tests/test_textutils.py`: 20 passed (5 in the new file).
  - `python -m doctest src/testbed_utils/qa_s5y.py`: the module docstring example passes.
  - Full `pytest`: 192 passed. The project secret `QA_SUITE_PASS` was set in the environment, so `tests/test_qa_project_secret.py` ran and passed. Its value is not recorded here.
- Not verified: CI, which does not trigger for this target branch (see above). There is no screenshot because the change is a library function with no UI.
