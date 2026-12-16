# Implementation log: 7673360a, `snake_case_pe` helper

## What was done
- Added `snake_case_pe.py` at the repository root. `snake_case_pe(text)` lower-cases the text, treats `-` and `.` as word separators like whitespace, and joins the words with `_`. `""` gives `""`.
- Added `test_snake_case_pe.py` beside it with the plan's 5 tests: lower-case and join, single word, empty string, hyphens, dots.
- Both files are exactly as the approved plan gives them, except for PEP 8 blank lines between the test functions.

## Departures
- From the story: hyphens and dots also separate words. The developer asked for this in the Halo chat, and the approved plan records it as a deliberate departure.
- From the plan: none.

## Verification (Python 3.12.15, the turn's virtualenv)
- `pip install -q -e ".[test]" && pytest`: 174 passed. This is the canonical gate, and it does not include the new test.
- `pytest test_snake_case_pe.py`: 5 passed.
- By hand: `snake_case_pe("  Hello\tBig-World.v1  ")` returned `'hello_big_world_v1'`.
- The repository configures no linter or formatter (see `.factory/testing.md`).

## Known open points (both flagged in the plan, left for the approver)
- **CI will not run the new test.** `pyproject.toml` sets `testpaths = ["tests"]`, so a bare `pytest` in CI skips the root-level test file. The fix would be to add the file to `testpaths`. The story's "Nothing else" rules that out, so it was not done.
- **Layout gate PLAY-G1.** The new root-level `.py` files go against the repository's `src/` / `tests/` layout rule. Expect the gate to report a blocker on each file. The story names these paths explicitly.

## Check round 1: findings left open, and why
All five findings report conflicts that the approved plan flagged before the build. Fixing any of them would mean departing from the story or from the approved plan. That decision belongs to the story owner or the approver, not the build, so this round changes no code.

- **F-bf51cc66 (hyphens and dots split words):** left as built. This is the developer's chat request, and the approved plan records it as a deliberate departure from the story. If the story owner wants whitespace-only splitting, remove `.replace("-", " ").replace(".", " ")` in `snake_case_pe.py` and the two related tests.
- **F-b52ad910 (CI does not collect the test):** left. The fix is to add the file to `testpaths` in `pyproject.toml` (the plan's alternative (a)), or to move the test under `tests/` (alternative (b)). The story's "Nothing else" and its explicit paths rule out both unless the approver chooses one. Until then, run the test explicitly with `pytest test_snake_case_pe.py`: 5 passed.
- **PLAY-G1, PLAY-G1-tests, F-7b936743 (files not under `src/` and `tests/`):** left. The story names `snake_case_pe.py` and `test_snake_case_pe.py` at the repository root, word for word. The gate's fix is the plan's alternative (b): `src/testbed_utils/snake_case_pe.py` and `tests/test_snake_case_pe.py`. That contradicts the story's paths, and the plan says it needs the story owner's agreement. The gate check was not weakened or suppressed. If (b) is chosen, it is a two-file move plus a change to the import (`from testbed_utils.snake_case_pe import snake_case_pe`), and it also closes F-b52ad910.
