## Summary
- Adds the line `QA S7 was here` as the first line of `README.md`; nothing else in the repository changes.

## What was done
- Inserted `QA S7 was here` (plain text, LF, no blank line after it) as line 1 of `README.md`, as the plan says. The old line 1 (`# Demerzel coding-phase testbed`) is now line 2, unchanged.

## Verification
- `qa-20261230/s7-base` is still at `0cf15e6`, so no rebase was needed.
- `git diff --stat origin/qa-20261230/s7-base -- README.md`: 1 insertion, 0 deletions. Apart from that line, the full diff holds only Halo's files under `stories/9d437015/`.
- No tests were run: no test reads `README.md`, and no code changed.

## Departures from the plan
- None.
