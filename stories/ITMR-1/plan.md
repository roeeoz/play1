# ITMR-1 — e2e-mr-feedback: a greeting script

## Context
The story asks for one new executable bash script, `qa/e2e-mr-feedback/greet.sh`. It prints exactly `hello from the factory` and exits 0. It is a QA fixture in a testbed repo (`play1`), and other scripts already sit under `qa/`. The repo has no linter or formatter. Its only gate is `pytest`, which runs in `.github/workflows/ci.yml` (see `.factory/testing.md`) and does not touch `qa/`.

Work branch: `halo/feat/itmr-1-20261202-123207`. Target branch: `it/mr-feedback-base-20261202`.

## Change (one new file)
Create `qa/e2e-mr-feedback/greet.sh`. The `qa/e2e-mr-feedback/` directory is new too. Its contents are exactly these two lines:

```bash
#!/usr/bin/env bash
printf '%s\n' 'hello from the factory'
```

- Commit the file as mode 100755. Run `chmod 755`, then check with `git ls-files -s`. If the filesystem drops the exec bit, run `git update-index --chmod=+x`.
- The script uses `printf` rather than `echo` so the output is exactly that one line.
- Add nothing else: no `set` options, no comments, no argument handling. The story asks for the minimum.

## Out of scope (from the story)
- Change no other code, test, CI or docs file. Add no README entry and no test script.

## The plan folder and "nothing else in the repository changes"
The platform puts this story's plan folder `stories/ITMR-1/` on the work branch: `plan.md`, which the platform writes, and the build's `implementation-log.md`. The repo already follows this convention: every earlier story has its folder under `stories/`, for example `stories/PLAY2-8/` and `stories/QA30S4-2/`. These files are the factory's record of the story. They are not repository code, tests or docs, so the plan reads the acceptance criterion as applying to everything outside `stories/ITMR-1/`. This is a deliberate reading of the story's literal wording. The build itself changes nothing outside `qa/e2e-mr-feedback/greet.sh` and the log the platform expects it to keep.

## Verification
1. `bash qa/e2e-mr-feedback/greet.sh; echo "rc=$?"` prints `hello from the factory` and then `rc=0`.
2. `[ "$(bash qa/e2e-mr-feedback/greet.sh)" = 'hello from the factory' ]` passes, and `bash qa/e2e-mr-feedback/greet.sh | wc -l` prints `1`.
3. `./qa/e2e-mr-feedback/greet.sh` runs directly, which confirms the shebang and the exec bit.
4. `git ls-files -s qa/e2e-mr-feedback/greet.sh` shows `100755`.
5. `git diff --name-only origin/it/mr-feedback-base-20261202...HEAD -- . ':!stories/ITMR-1'` lists only `qa/e2e-mr-feedback/greet.sh`.
6. The repo gate `pip install -q -e ".[test]" && pytest` still passes; the change does not affect it.
