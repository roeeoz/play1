# Plan — QA-20261230-S7-P preview

## Context
The story asks for one line of text, `QA S7 was here`, at the top of the README, and no other change. The merge request targets `qa-20261230/s7-base`. That branch is currently at the same commit as the working branch (`0cf15e6`), so the README on the base is the one in the checkout.

## The change (repository `play1-79db628f23`)
- `README.md`: insert `QA S7 was here` as the new line 1, followed by one blank line. The current heading `# Demerzel coding-phase testbed` follows it unchanged. No other file changes.

## Decisions
- **Exact text:** `QA S7 was here`, written as plain text with no markdown formatting and no trailing period.
- **Line endings:** the README uses LF and has no BOM (checked). The new lines use LF, and no BOM is added.

## Tests
- No new tests: no test reads `README.md` (checked `tests/`, `e2e/`, `qa/`). The repository's `pytest` gate in `.factory/testing.md` runs after the build.
- Manual check: `git diff --stat qa-20261230/s7-base` shows only `README.md`, with exactly 2 insertions and 0 deletions. `git diff qa-20261230/s7-base` shows only the added text line and the blank line above the unchanged heading.
- Before the merge request is opened, confirm that `qa-20261230/s7-base` has not moved past `0cf15e6`. If it has, rebase onto it and repeat the check.

## Left out
- Any other edit to the README or to other files, as the story says ("and nothing else").

## Departures from the story
- One blank line is added after the text. It is formatting only, so the text stays visually apart from the heading in the raw file. Without it the README would still render the same.
