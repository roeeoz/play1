# TERM-1 — e2e-terminal: add a terminal-check note

## Context
The story asks for a new file `docs/terminal-check.md` in the `play1` repository with exactly one line, `The terminal check ran.`, and nothing else. It is an end-to-end check of the factory pipeline. No code, tests or CI change.

## Repository facts (checked during planning at `ede6b4d`)
- `docs/` exists. It already holds `docs/argo-agent-runs.md` and `docs/plans/`, so no new directory is needed.
- `docs/terminal-check.md` does not exist, so this is a new file and not an overwrite.
- No test under `tests/` reads anything in `docs/`. The only "docs" matches are docstring checks.
- There is no `CI_FAIL` file at the repo root. The `gate` job in `.github/workflows/ci.yml` fails only if one exists.

## Change
- Create `docs/terminal-check.md` in `play1` on branch `halo/feat/term-1-20261218-125054`, with exactly this content:
  ```
  The terminal check ran.
  ```
  - The text is followed by one trailing newline and nothing more: 24 bytes in total. **This is an interpretation.** I read "one line" as one newline-terminated line, the POSIX convention that git and editors expect; without it, git reports "No newline at end of file". If the developer wants the exact 23 bytes with no newline, drop it.
  - The single quotes in the story only mark the text and are not part of the file. No heading, no front matter, no other text.
- **If the build finds that `docs/terminal-check.md` already exists** (it did not at planning time), stop and report it. Do not overwrite it.
- No other repository file is created, edited or deleted. No README or index links to the new file.
- **Plan folder:** the platform writes `stories/TERM-1/plan.md`, and the build process keeps `stories/TERM-1/implementation-log.md`. Neither is part of the story's deliverable. The build does not edit `plan.md`, and it adds nothing else under `stories/TERM-1/`.

## Verification
- `cat docs/terminal-check.md` prints exactly `The terminal check ran.`. `wc -c` gives 24 and `wc -l` gives 1.
- `git diff --stat main...HEAD -- . ':!stories/TERM-1'` shows only the one added file.
- Check that there is still no `CI_FAIL` at the repo root. If one has appeared, report it and do not delete it.
- Run the repo gate from `.factory/testing.md`: `pip install -q -e ".[test]" && pytest`. This is a pre-push sanity check. CI's run at the pushed head is the authoritative result.
