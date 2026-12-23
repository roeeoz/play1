## Summary

- `play1`: new `tools/greet_connectors.py` prints `Shalom Halo 7391`. That is the he-IL greeting in “greetings.xlsx”, sheet Texts, cell B212. The text is hardcoded, so the script does not read the workbook when it runs.
- `play1`: new `tests/test_greet_connectors.py` runs the script with `sys.executable`. It checks for exit code 0, the exact stdout `Shalom Halo 7391\n` and an empty stderr.
- Built as the plan says, with no departures. The full suite passed locally (180 tests).
- **This change fails the repository's layout gate, deliberately (PLAY-G1, left open).** Rule 1 in `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md` says Python source lives under `src/`. The story asks for this exact path, `tools/greet_connectors.py`. Moving the script under `src/` would clear the gate, but it would no longer be what the story asked for. Splitting it does not help: any `.py` file under `tools/` still breaks rule 1. The build keeps the story's path. Whoever merges decides between two options:
  - Accept the path as an exception. `main` already has Python outside `src/`, in `qa/` (for example `qa/qa_20261218_s1_web.py`).
  - Ask for the script under `src/`. That means moving one file and changing the `SCRIPT` path in `tests/test_greet_connectors.py`.

## Log

**Step 0 (checking the greeting in the workbook).** I used the inputs helper on `inputs/2d969772-greetings.xlsx`:
- `find he-IL` returns only `Texts!A212`.
- `sheet --sheet Texts --range A212:B212` returns `he-IL,Shalom Halo 7391`.
- `find he` finds nothing else that could be a Hebrew code. Its only other match is `About!A2`, which is prose.

**Change.** Commit `0b634f7` adds two files, as the plan describes. The script has no shebang and keeps mode 644. The `tools/` folder has no `__init__.py`.

**Ran** (in the turn's virtualenv, Python 3.14):
- `python3 tools/greet_connectors.py | od -c` shows exactly `Shalom Halo 7391\n`.
- `pip install -q -e ".[test]" && pytest` (the local gate in `.factory/testing.md`) gave 180 passed.
- I removed the run's leftovers afterwards: `.pytest_cache`, `egg-info` and `__pycache__`.

**Not verified here.** CI runs on Python 3.12 (`.github/workflows/ci.yml`). This run used 3.14. The script and the test use only the standard library.

## Turn 2: the checks' findings

- **PLAY-G1** (repo-gate rule 1, Python source outside `src/`): left open on purpose. The story names `tools/greet_connectors.py`, and the instructions are that the story stands over the plan, so the build does not move the file away from the path the story asked for. Satisfying both is impossible, since any Python file at that path breaks rule 1. This is a conflict between the story and a repository rule, and the person merging settles it. The *Summary* above sets out both options.
- **F-e86ce0a6** (the conflict was not flagged): fixed. The *Summary*, which is the merge request's description, now states the conflict and the two ways to settle it. The plan stays as approved; its "Departures from the story: None" holds, because the code keeps the story's path.
- No code changed in this turn, so the earlier test run (180 passed) still applies.
