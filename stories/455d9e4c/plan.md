# Plan: QA-20261223B-S6 sandbox note

## Context
The story asks for one small Markdown file, `qa/20261223b-s6/sandbox.md`, containing a single line of text. Nothing else changes. Other QA stories put their artifacts in the same `qa/<date>-<story>/` folder layout (for example `qa/20261223-s3/note.txt`).

## The change (repo `play1`, branch `halo/feat/455d9e4c-20261223-195024`)
- **Create** `qa/20261223b-s6/sandbox.md` (a new folder) holding exactly one line, `hello from the sandbox`, followed by a single trailing newline.
- This is the only file the build changes.

## Decisions
- **No trailing period (a judgment call):** the story ends with "a single line of text: hello from the sandbox." The plan reads that last period as the end of the story's sentence, not as part of the line, so the file holds `hello from the sandbox`. If the period is meant to be part of the text, the only change is to add it.
- The file has no Markdown heading or front matter, because the story says it holds a single line.

## Tests
- None, as the story asks. Verify by hand: `cat qa/20261223b-s6/sandbox.md` prints `hello from the sandbox`, and `git diff --stat main...HEAD -- . ':!stories/455d9e4c'` lists only `qa/20261223b-s6/sandbox.md`.

## Left out
- No code, tests, CI or docs changes, and no README index entry.

## Departures from the story
- None in the build's change. The branch also carries the plan folder `stories/455d9e4c/` (`plan.md`, `implementation-log.md`). The platform writes that folder for every story, so it is not part of the change the story asks for.
