# Plan — ED5A88-2: e2e-dev: a greeting note

## Context
The story asks for one new file, `e2e/greeting.md`, holding the single line "Good morning", and nothing else (no code, no tests). The story is on the built-in tracker. Its description has no linked artifacts and names no blocker or epic material, so this plan has no *Unfinished dependencies* section. The merge request's Summary does not open with "Started ahead of its dependencies".

## The change — `roeeoz/play1`
- **Create** `e2e/greeting.md` (the `e2e/` directory does not exist yet) with this exact content: `Good morning` and one trailing newline (POSIX text-file convention). No heading, no punctuation, no other lines.
- No other file in the repo changes.
- The plan folder `stories/ED5A88-2/` (`plan.md`, `implementation-log.md`) is written by the platform and the build log, not by this change. It rides on the same work branch, as in every other story under `stories/`. The developer's change is only `e2e/greeting.md`.

## Decisions
- File content is `Good morning\n`: the story's text verbatim, plus a trailing newline. This is the conservative reading of "a single line".
- The file is committed as is. Checked: `git check-ignore -v e2e/greeting.md` matches no rule, so no `.gitignore` change and no forced add.

## Tests
- The story says no tests, so none are added.
- The gate does not see the new file:
  - `pyproject.toml` sets `[tool.pytest.ini_options] testpaths = ["tests"]`, so pytest never collects from `e2e/`. A `.md` file is not a test module anyway.
  - The CI's other job (`gate` in `.github/workflows/ci.yml`) checks only for a root `CI_FAIL` file.
- The build still runs the local gate once (`pip install -q -e ".[test]" && pytest`, from `.factory/testing.md`) to confirm it stays green.

## Verification
- `cat e2e/greeting.md` prints exactly `Good morning`, and `wc -l e2e/greeting.md` shows 1.
- `git diff --stat main...HEAD -- . ':!stories/ED5A88-2'` lists only `e2e/greeting.md`.
- The local `pytest` run passes.

## Left out
- No code, tests, README links or CI changes, as the story says.
