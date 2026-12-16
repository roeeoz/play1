# SBA-3 — implementation log

## What changed
- `src/testbed_utils/textutils.py`: added `reverse_text(text: str) -> str`, returning `text[::-1]`, after `whisper`. It has a docstring with a `>>>` example, like the other helpers.
- `tests/test_textutils.py`: added `reverse_text` to the import and a `TestReverseText::test_basic` test (`"hello"` → `"olleh"`).

## Departures
- Same as the plan: the story says `testbed_utils/textutils.py`, but the module is `src/testbed_utils/textutils.py` because the repo uses a src layout. No other departures.
- Not exported from `testbed_utils/__init__.py`. The plan keeps that out of scope.

## Verification
- `pip install -q -e ".[test]" && pytest` (the local gate from `.factory/testing.md`), in the turn's virtualenv: 174 passed.
- `python -m doctest src/testbed_utils/textutils.py`: 5 passed, including the new example.
- The repo has no linter or formatter configured.
- Not verified here: CI on the merge request. Its result at the head commit is the record.

## Check round 1
- **F-90baff6c** (note: `reverse_text` is not re-exported from `testbed_utils/__init__.py`): left open on purpose. The approved plan lists this export under "Out of scope", and the story doesn't ask for it. The finding itself says adding it would need a new decision, not a fix. So for now `from testbed_utils import reverse_text` raises ImportError, and only `from testbed_utils.textutils import reverse_text` works. If the reviewer wants it consistent with the other helpers, the follow-up is to add it to the import and to `__all__` in `src/testbed_utils/__init__.py`. No code changed in this round.
