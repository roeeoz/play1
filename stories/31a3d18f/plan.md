# Plan — QA-20261230-S7-A auto

## Context
The story asks for one line, `QA S7 auto`, added at the very end of `README.md`, with nothing else changed. There is no Jira ticket, so there is no linked epic, attachment or web link to read.

## The change — repository `play1-79db628f23`
- **`README.md`**: add the line `QA S7 auto` after the current last line (`Nothing is stored when a request is rejected.`). The file already ends with a newline, so the new text is `QA S7 auto\n`, which keeps the file ending in a newline. Do not add a blank line before it and do not change any other line.
- The working branch `halo/feat/31a3d18f-20261230-064040` is at the same commit as the merge-request target `qa-20261230/s7-base` (0cf15e6), so nothing needs rebasing.

## Decisions
- **No blank line before the new line.** The story says to add one line, so the only addition is that line.
- **Plain text, no Markdown formatting.** The line is exactly `QA S7 auto`.

## Tests
- No new tests: this is a documentation change. No test or CI step reads `README.md`. Only `pyproject.toml` (`readme = "README.md"`) uses it, as the package's long description, and nothing checks that text.
- Check that `git diff --stat origin/qa-20261230/s7-base` shows `README.md | 1 +` and `1 file changed, 1 insertion(+)`, and nothing else. The repository's own `pytest` gate runs after the build (see `.factory/testing.md`).

## Left out
- Nothing else is changed: no other files, no edits to the existing README text and no CHANGELOG entry.
