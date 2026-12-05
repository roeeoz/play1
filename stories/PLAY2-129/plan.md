# PLAY2-129 — QA-20261205-S3: add `qa/qa-20261205-s3.md`

## Context
QA sanity run QA-20261205-S3 needs a traceable change in `roeeoz/play1`: one new marker file. No product behaviour changes.

Repo facts, checked in the checkout at `8f4843b` (the current `origin/main`):
- `qa/` already exists and holds earlier QA markers. `qa/qa-20261205-s3.md` does not exist yet.
- `git check-ignore` does not match `qa/qa-20261205-s3.md`, so the commit will not silently leave the file out.
- No `CI_FAIL` file exists at the repo root, so CI's `gate` job passes.
- The repo has no CLAUDE.md or AGENTS.md. `.factory/testing.md` names `pytest`, run after `pip install -e ".[test]"`, as the only gate.

## Change (repo `roeeoz/play1`, branch `halo/feat/play2-129-20261205-141351`)
1. Create `qa/qa-20261205-s3.md` with exactly this one line, ending in a single newline (`\n`):
   ```
   QA sanity run QA-20261205-S3 was here.
   ```
   - No BOM. LF line ending. No blank lines, heading or front matter.
2. Commit only that file, with a commit message that references `PLAY2-129`. Change no other file in the repo: no tests, docs, CI or README.

## Departure from the story: the plan folder is merged too
The story says "The change touches only that file." The platform also commits this story's plan folder to the same branch: `stories/PLAY2-129/plan.md`, and after the build, `implementation-log.md`. The build does not add, strip or edit these files. Removing them is outside the story's scope, and the platform rewrites them.

This follows the repo's existing practice. `origin/main` already holds the plan folders of earlier merged stories, for example `stories/PLAY-156/` and `stories/PLAY-172/`. So the merge request will list `qa/qa-20261205-s3.md` plus the `stories/PLAY2-129/` files. The plan meets the criterion as "the story's own change touches only that file". The reviewer of the merge request should know about this narrowing.

## Decisions / assumptions
- **Trailing newline.** "Exactly one line" is read as one line ending in a POSIX newline. This is the usual form of a text file, and `git diff` then does not show "No newline at end of file". If the author meant the bare bytes with no newline, the fix is to remove one byte.
- **Local test run.** The gate runs locally because the platform rules require it, and CI runs it again on the merge request. `pip install -e` creates `src/*.egg-info/`, which `.gitignore` ignores through `*.egg-info/` (checked). The build confirms `git status --porcelain` shows nothing extra before it commits.

## Verification
- `cat -A qa/qa-20261205-s3.md` prints `QA sanity run QA-20261205-S3 was here.$`.
- `wc -l < qa/qa-20261205-s3.md` prints `1`, and `wc -c` prints `39`.
- `git diff --name-only main...HEAD` runs with no pathspec exclusion. Its output must be `qa/qa-20261205-s3.md` plus only `stories/PLAY2-129/plan.md` and `stories/PLAY2-129/implementation-log.md`. Any other path fails the check.
- `pip install -q -e ".[test]" && pytest` passes. Afterwards, `git status --porcelain` shows no untracked or modified files beyond the commit.
