## Summary

- **Started ahead of its dependencies.** SCRUM-158 (agree the wording of the farewell line) was not Done when the build started. For now, the script prints the provisional line `goodbye world`. Once SCRUM-158 is Done, if the agreed wording is different, only the text in the script's one `echo` line needs to change.
- Adds `e2e-writes/farewell.sh` (git mode `100755`), in the same style as `hello-world/hello.sh`. It prints `goodbye world` to stdout and exits 0.
- No other code changes. The diff also contains Halo's story records under `stories/SCRUM-159/`.
- No test was added, because the story allows no other change. A test like `tests/test_hello_sh.py` can be added if the story owner wants one.

## Build

- Created `e2e-writes/farewell.sh` with `#!/bin/bash` and `echo "goodbye world"`, and committed the executable bit. This follows the plan with no departures.

## Verification

- `./e2e-writes/farewell.sh` prints exactly one line, `goodbye world`, and exits 0.
- Nothing is written to stderr (0 bytes).
- `git ls-files -s` shows mode `100755`.
- Not run: the plan's `pytest` step. This build step excludes full suites, and no Python code changed.
