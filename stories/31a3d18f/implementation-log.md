## Summary
- Added the line `QA S7 auto` at the very end of `README.md`. Nothing else in the repository was changed.

## What was done
- Appended `QA S7 auto\n` after the last line of `README.md`, following the plan: no blank line before it, and the file still ends with a newline.
- Checked: compared with `origin/qa-20261230/s7-base` (leaving out the story's own `stories/` documents), the diff is `README.md | 1 +`, which is 1 file changed and 1 insertion.

## Departures from the plan
- None.

## Not verified
- No tests were run. This is a documentation-only change and no test reads `README.md`. The repository's pytest gate runs in the later step.
