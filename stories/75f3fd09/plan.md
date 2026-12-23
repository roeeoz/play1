# Plan: QA-20261223B-S7 A note

## Context
The story asks for one new note file in the play1 repository. Nothing else in the code changes.

## The change (play1)
- Create `qa/20261223b-s7/a.md`. Its content is exactly the line `hello from A` followed by one `\n` (13 bytes). There is no Markdown heading, no blank line and no other text.

## Decisions
- Path and content follow the story exactly: lowercase `20261223b-s7`, file `a.md`.
- Trailing newline: "exactly the line" is read as one complete text line, so it ends in a single `\n`. This matches the repo: both existing notes, `qa/20261223-s3/greeting.txt` and `qa/20261223-s3/note.txt`, end in a single `\n` (checked with `tail -c1 | od -c`).
- Plan folder: play1 is also the project's artifacts repo. The Halo platform commits `stories/75f3fd09/plan.md` on the story's work branch, and the build's log `stories/75f3fd09/implementation-log.md` goes there too. Those files will appear in the merge request's diff next to `a.md`. Earlier stories' plan folders reached `main` the same way, for example `stories/PLAY-207/plan.md` and `stories/PLAY-207/implementation-log.md`. Keeping them off the branch is the platform's decision, not the build's. In the change itself, the build adds no file other than `a.md`.

## Tests
- None, as the story asks.
- Check: `od -c qa/20261223b-s7/a.md` shows exactly `h e l l o   f r o m   A \n`.
- Check: `git diff --stat main...HEAD` lists `qa/20261223b-s7/a.md` and nothing outside `stories/75f3fd09/`.

## Left out
- No tests, no README or docs update, no other files. The story rules these out explicitly.

## Departures from the story
- The merge request will also show `stories/75f3fd09/plan.md` and `implementation-log.md`, so it lists more than the one file the story asks for. The platform writes these workflow records and the build cannot leave them out. The code change itself is `a.md` alone.
