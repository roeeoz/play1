# ITMR-2 — e2e-mr-feedback-2: a farewell script

## Context
Story ITMR-2 asks for one new executable bash script, `qa/e2e-mr-feedback-2/bye.sh`, that prints exactly `goodbye from the factory` and exits 0. No other code, test or doc changes. Repo `play1`, work branch `halo/feat/itmr-2-20261203-083542`, target branch `e2e-mr-feedback-20261203`.

## Change (the only file the build adds)
Create `qa/e2e-mr-feedback-2/bye.sh` with exactly these two lines (plus the trailing newline):

```bash
#!/usr/bin/env bash
printf 'goodbye from the factory\n'
```

- Shebang `#!/usr/bin/env bash` exactly as the story says. No comment or other content: the story asks for nothing more.
- `printf` with an explicit `\n` gives exactly one line of output; exit status is 0 (printf succeeds).
- Mode 755: `chmod 755`, and ensure git records `100755` (`git update-index --chmod=+x` if the filesystem doesn't carry the bit).

## Departure from the story: the story's plan folder is on the branch too
The story's criterion is "Nothing else in the repository changes". This repo is also the factory's artifacts repo: the platform commits the story's plan folder `stories/ITMR-2/` (`plan.md`, and after the build `implementation-log.md`) on this same work branch, so the merge request will also carry those files. The build doesn't write them as code and can't keep them off the branch. This is how the repo already works: earlier stories' folders (e.g. `stories/PLAY-175/`, `stories/PLAY-94/`) are already on the target branch `e2e-mr-feedback-20261203`.
- The plan reads the criterion as covering the repository's code, tests and docs. The build adds nothing outside `qa/e2e-mr-feedback-2/bye.sh`, and nothing under `stories/` beyond what the platform writes for ITMR-2.
- Verification shows the full diff with no exclusions, so the reviewer sees exactly what the merge brings.
- If those files shouldn't land, the place to drop them is the merge request, before merging. That's for the person merging to decide, and the build can't do it.

## Other decisions
- No test and no docs (nothing under `tests/`, `README.md` untouched), per the story.
- Don't create `CI_FAIL` and don't touch `.github/`.

## Verification
From the repo root:
1. `bash qa/e2e-mr-feedback-2/bye.sh; echo "exit=$?"` → `goodbye from the factory` then `exit=0`.
2. `bash qa/e2e-mr-feedback-2/bye.sh | od -c` shows exactly `goodbye from the factory\n` (one line).
3. `./qa/e2e-mr-feedback-2/bye.sh` runs directly (executable bit works).
4. `git ls-files -s qa/e2e-mr-feedback-2/bye.sh` shows `100755`; the file has exactly two lines.
5. `git diff --stat e2e-mr-feedback-20261203...HEAD` (no exclusions) lists only `qa/e2e-mr-feedback-2/bye.sh` plus, if already committed, files under `stories/ITMR-2/`. Any other path is a failure. Record the output in the implementation log.
6. Repo gate per `.factory/testing.md`: `pip install -q -e ".[test]" && pytest` stays green (unchanged suite).
