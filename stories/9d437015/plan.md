# Plan — QA-20261230-S7-P preview

## Context
The story asks for one line of text, `QA S7 was here`, at the top of the README, and no other change. The merge request targets `qa-20261230/s7-base` (at `0cf15e6`). The working branch adds only Halo's plan commit on top of it (`stories/9d437015/plan.md`), so the README on the base is the one in the checkout.

## The change (repository `play1-79db628f23`)
- `README.md`: insert `QA S7 was here` as the new line 1, with no blank line after it. The current line 1, `# Demerzel coding-phase testbed`, becomes line 2, unchanged. No other file changes.

## Decisions
- **Exact text:** `QA S7 was here`, written as plain text with no markdown formatting and no trailing period, ending in a single LF.
- **Line endings:** the README uses LF and has no BOM (checked). The new line uses LF, and no BOM is added.

## Tests
- No new tests: no test reads `README.md` (checked `tests/`, `e2e/`, `qa/`). The repository's `pytest` gate in `.factory/testing.md` runs after the build.
- Manual check: `git diff --stat qa-20261230/s7-base -- README.md` shows exactly 1 insertion and 0 deletions. `git diff qa-20261230/s7-base` shows that line, and otherwise only Halo's own files under `stories/9d437015/` (plan, build log). Earlier merged stories carry their `stories/<id>/` files the same way (e.g. `e68ccd8`), so this is the repository's convention.
- Before the merge request is opened, confirm that `qa-20261230/s7-base` has not moved past `0cf15e6`. If it has, rebase onto it and repeat the check.

## Left out
- Any other edit to the README or to other files, as the story says ("and nothing else").
- A blank line after the new line: the developer chose the strictly literal reading (exactly one line added). The heading still renders as a heading, because a `#` heading can directly follow a paragraph line.

## Departures from the story
- None.
