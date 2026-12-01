# ONEPOD-1 — implementation log

## What was done
Built the approved plan as written, with no departures. One commit on `halo/feat/onepod-1-20261201-005527`:
- `scripts/onepod_hello.py` (new): prints `one pod` and exits 0. It uses only the standard library. There is no `__init__.py` and no `pyproject.toml` entry.
- `tests/test_onepod_hello.py` (new): runs the script with `sys.executable` in a subprocess. It asserts exit code 0, stdout exactly `"one pod\n"`, and empty stderr.

No existing file was changed.

## What was run (Python 3.12.15, the turn's virtualenv)
- `python scripts/onepod_hello.py; echo "exit=$?"` printed `one pod`, then `exit=0`.
- `pip install -q -e ".[test]"`, then `pytest tests/test_onepod_hello.py`: 1 passed.
- `pytest` (full suite): 160 passed.
- `git show --stat HEAD`: only the two new files.
- Security checklist: no secrets, ID numbers, SQL, TLS settings, network hosts or dependencies are involved.

## Not verified here
- CI on the merge request is the authoritative test result. The runs above are local only.
- The trailing newline from `print` is assumed to be allowed by "prints exactly `one pod`", as in the plan's assumption.

## Fix round 1: PLAY-G1 (layout gate: "Python source lives under `src/`") is left open on purpose
No code change in this round. The finding conflicts with the story, and the story stands.
- The story's acceptance criterion is literally `python scripts/onepod_hello.py` prints `one pod`. The approved plan and summary also name `scripts/onepod_hello.py`.
- The gate's fix, moving the file to `src/` and updating the test, would break that acceptance criterion. The command the story names would then fail with "No such file".
- Keeping a thin `scripts/onepod_hello.py` wrapper around a module in `src/` does not help. It is still a `.py` file outside `src/`, so rule 1 fails either way. It would also add a third file, against "No other file changes".
- So rule 1 and the story's acceptance criterion cannot both hold. Choosing between them belongs to the person who reviews this, not to the build. Ways to resolve it:
  (a) accept the exception for this story and merge as is;
  (b) amend the story to name a path under `src/`, after which the move is a two-line change (the file's location and `SCRIPT` in `tests/test_onepod_hello.py:6`);
  (c) widen the gate's rule 1 to allow `scripts/`.
- Test results are unchanged from the build: `pytest` 160 passed, and the new test passes.
