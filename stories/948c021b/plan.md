# Plan — QA-20261223B-S7 B note

## Context
The story asks for a single new note file in the play1 repo. Nothing else changes.

## The change (play1)
- Create `qa/20261223b-s7/b.md` (both the directory and the file are new). Its content is exactly the line `hello from B`, ending in one trailing newline.

## Decisions
- The file is exactly 13 bytes: `hello from B` followed by one `\n` (LF). There is no other content: no heading, no front matter, no BOM, no CRLF.
- The trailing newline makes it one POSIX line, which matches the repo. Checked with `tail -c1 | od -c`: every existing note under `qa/` ends in `\n` (`qa/20261223-s3/note.txt`, `qa/20261223-s3/greeting.txt`, `qa/qa-20261207-s3.md`, `qa/qa-20261207b-s1.md`).

## Tests
- None. The story rules them out. To check the file: `od -c qa/20261223b-s7/b.md` shows exactly `h e l l o   f r o m   B \n` (13 bytes), and `git status` shows only that new file outside `stories/948c021b/`.

## Left out
- No tests, no other files, no README or docs updates, as the story says.
