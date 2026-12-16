# Implementation log: 7673360a, `snake_case_pe` helper

## What was done
- `src/testbed_utils/snake_case_pe.py`: `snake_case_pe(text)` lower-cases the text, treats `-` and `.` as word separators like whitespace, and joins the words with `_`. `""` gives `""`.
- `tests/test_snake_case_pe.py`: the plan's 5 tests (lower-case and join, single word, empty string, hyphens, dots). It imports the helper with `from testbed_utils.snake_case_pe import snake_case_pe`.

## Departures
- **From the story, about which characters split words:** hyphens and dots also separate words. The developer asked for this in the Halo chat, and the approved plan records it as a deliberate departure.
- **From the story and the plan, about file paths:** the files are no longer at the repository root, which is what the story and plan asked for. In the story chat, the developer asked for them to be moved to `src/testbed_utils/snake_case_pe.py` and `tests/test_snake_case_pe.py`, and agreed to the new paths. This is the plan's alternative (b). It follows the layout rule PLAY-G1 (source under `src/`, tests under `tests/`). It also lets the canonical `pytest` collect the test, because `testpaths = ["tests"]`. `pyproject.toml` is unchanged.

## History
1. Build: both files were added at the repository root, as the story and plan specified.
2. Check round 1: the layout gate reported PLAY-G1 blockers on both files (PLAY-G1, PLAY-G1-tests). The review flagged the same issue (F-7b936743), noted that CI did not collect the test (F-b52ad910), and raised the hyphen/dot scope (F-bf51cc66). All were left open for the developer to decide, because the fixes went against the story.
3. Developer's request: both files were moved with `git mv` (history is kept), and the test's import was updated. The code did not change.

## Verification (Python 3.12.15, the turn's virtualenv)
- `pip install -q -e ".[test]" && pytest` (the canonical gate): 179 passed, up from 174 before the move. The 5 new tests are now part of the gate and run in CI.
- `pytest tests/test_snake_case_pe.py -v`: 5 passed.
- The repository configures no linter or formatter (see `.factory/testing.md`).

## Status of check-round-1 findings
- PLAY-G1, PLAY-G1-tests, F-7b936743: fixed by the move.
- F-b52ad910: fixed. The test is under `tests/`, so a bare `pytest` and CI collect it.
- F-bf51cc66 (hyphens and dots): still open, as built. The approved plan includes this behaviour because the developer asked for it in the chat. If whitespace-only splitting is wanted, remove `.replace("-", " ").replace(".", " ")` in `src/testbed_utils/snake_case_pe.py` and the two related tests.

## Check round 2: findings left open, and why
Neither finding is a defect in the code. Both ask the merger to confirm a scope decision with the story owner. The build cannot make that decision, and changing the code back would undo what the developer asked for, so this round changes no code.

- **F-3ccf2f47 (files under `src/` and `tests/` instead of the root):** left as moved. The developer asked for the move in the story chat on 2026-12-16 ("I agree to the new paths"). It is the plan's alternative (b), and it is what makes the layout gate PLAY-G1 and the CI test collection pass. Moving the files back would bring both problems back. The published story text and `plan.md` still name the root paths. Updating them is up to the story owner, through the platform, not this build. One side effect: `testbed_utils.snake_case_pe` is now part of the installed `testbed-utils` package. The finding also noted that the log explaining the move was not committed. This log is what the platform commits beside the plan when it publishes the branch, so the branch will carry this explanation.
- **F-bf51cc66 (hyphens and dots):** unchanged from round 1. The developer asked for this behaviour, and the approved plan records it. It is reversible as described above.

## Chat request: add `test_single_word` (not made)
In the story chat, the developer asked for one more test in `tests/test_snake_case_pe.py`, named `test_single_word`, for a single word, and nothing else. That file already has `test_single_word` (`assert snake_case_pe("Hello") == "hello"`), committed since the first build. A second function with the same name would silently replace the first. Python rebinds the name, so pytest would still collect 5 tests, and the original test would disappear without any error. No code changed. The request is put back to the developer: either the existing test is what was wanted, or the new test needs a different name and a different input.

## Check round 3: same two findings, still left open
The checks reported F-bf51cc66 and F-3ccf2f47 again, with no new facts. Both are still open, for the reasons in "Check round 2" above. Each one records a change the developer asked for in the story chat: hyphen/dot splitting, and the move to `src/` and `tests/`. Undoing either would go against that request. Deciding whether the published story should be updated to match is up to the story owner. The code is unchanged since `5fdece1`. On that head, `pytest` passes with 179 tests, including the 5 tests in `tests/test_snake_case_pe.py`.

## Restarted turn (no note), 2026-12-16
The build was restarted with no new request. The branch was checked at `92abd74`, and the code is unchanged since `5fdece1`. In a fresh virtualenv, `pip install -q -e ".[test]" && pytest` gave 179 passed, and `pytest tests/test_snake_case_pe.py` gave 5 passed. Nothing new was committed. F-bf51cc66 and F-3ccf2f47 are still open, for the reasons given in "Check round 2" above.

F-bf51cc66 and F-3ccf2f47 were reported again after the restarted turn, with no new facts. Both are still open, for the reasons in "Check round 2". No code was changed.
