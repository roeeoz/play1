# Implementation log: add a `reverse_words` helper (story db2698d1)

## What changed
- `src/testbed_utils/textutils.py`: added `reverse_words(text)` after `whisper()`, at the end of the file.
  It returns `" ".join(reversed(text.split()))`. Runs of whitespace collapse, leading and trailing
  whitespace is dropped, and `""` returns `""`.
- `tests/test_textutils.py`: added `TestReverseWords.test_reverses_and_collapses_whitespace` at the end of the file.

Both changes only add lines at the end of each file. No existing line changed.

## Departures from the plan
None. As the plan says, the test imports `reverse_words` inside the test body, not on the file's top
import line, so the change stays at the end of the file. The developer can move it to the top import
line if they prefer.

## Verification
- Ran the local gate from `.factory/testing.md` in the turn's virtualenv:
  `pip install -q -e ".[test]" && pytest` gave **174 passed**.
- `git diff` showed only the appended lines in the two files.
- There is no linter or formatter configured in the repository.

## Not verified here
The CI run on the merge request's head commit is the authoritative test result.

## Check round 1: findings left open
- **F-bc7f1314: `reverse_words` is not re-exported from `testbed_utils`. Left open on purpose.**
  `src/testbed_utils/__init__.py` imports the other textutils helpers (line 14) and lists them in
  `__all__`, but not `reverse_words`. So `from testbed_utils import reverse_words` fails, while
  `from testbed_utils.textutils import reverse_words` works. The story says "Nothing else" beyond the
  two appended blocks, and the finding itself says not to change this in this story. Adding the export
  is a separate scope decision for the person who merges, for example a follow-up story that adds
  `reverse_words` to the import on line 14 and to `__all__`. No code changed in this round.
