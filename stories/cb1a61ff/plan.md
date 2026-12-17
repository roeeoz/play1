# Plan: e2e-azure build with the new token

## Context
The story asks for one new file, `e2e-azure-c.txt`, at the root of `roeeoz/play1`. It holds the single line `hello`. The story says no test is needed and nothing else should change. It is an end-to-end check that the factory can build and deliver with the new token. Target branch: `main`. Work branch: `halo/feat/cb1a61ff-20261217-083119`.

## Change
- **Create** `e2e-azure-c.txt` at the repo root. Its content is exactly `hello` followed by one trailing newline (`hello\n`, 6 bytes, LF line ending).
  - Decision: add a trailing newline. That is the POSIX convention for "a single line" and keeps `git diff` free of a "No newline at end of file" warning.
- The build changes no other repository file: no tests, no README entry, no CI change, no `CI_FAIL` file. A `CI_FAIL` file would trip the `gate` job in `.github/workflows/ci.yml`.

## Plan-folder files (not part of the story's change)
The platform, not the build, writes this plan to `stories/cb1a61ff/plan.md` on the work branch. The build session also keeps `stories/cb1a61ff/implementation-log.md` there. This is a platform rule from the factory's task instructions: this repo is also the project's artifacts repo. Every earlier story folder under `stories/` on `main` follows the same pattern. These files are factory records, not product code. The platform does not count changes in the plan folder as the story's change: a story whose only change is there opens no merge request. "Nothing else" is read as applying to the product code. The build adds nothing outside the plan folder except `e2e-azure-c.txt`.

## Facts checked while planning
- **The file does not exist yet:** after `git fetch origin main`, `origin/main` is still at `c032df9`, the commit the work branch was cut from, and `e2e-azure-c.txt` is not in its tree. Before creating the file, the build re-runs `git fetch origin main && git ls-tree origin/main --name-only | grep -x e2e-azure-c.txt`.
  - If the file has appeared on `main` with exactly `hello\n`, the build makes no change and says so in the implementation log.
  - If it has appeared with different content, the build stops and reports it instead of overwriting.
- **Nothing reads root `.txt` files:** grepping `tests/`, `src/`, `pyproject.toml` and `.github/workflows/` for globs, directory listings and the file name finds only two directory scans:
  - `tests/test_hello_sh.py:42` lists `hello-world/`.
  - `tests/test_play1_cli.py:87` walks `src/`.

  Neither looks at the repo root.

  CI (`.github/workflows/ci.yml`) has two jobs:
  - `test`: `pip install -e ".[test]"`, then `pytest`.
  - `gate`: checks only for `CI_FAIL`.

  A new root `.txt` file affects neither job.

## Verification
- `cat -A e2e-azure-c.txt` prints exactly `hello$`.
- `wc -c e2e-azure-c.txt` prints `6`.
- `git diff --stat main...HEAD -- . ':!stories/cb1a61ff'` shows only `e2e-azure-c.txt` added.
- No local `pytest` run: the story waives tests and the change touches no code. The authoritative check is the CI `test` and `gate` run at the head commit of the merge request.

## Assumptions (for the MR reviewer)
- "Repository root" means the root of `roeeoz/play1`, the only target repo.
- No decision here needs a person before the build.
