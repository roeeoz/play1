# ELT-3 — implementation log

## What changed

`README.md` only. One sentence was added to the end of the first paragraph,
in the same paragraph and wrapped like the text around it:

> This repository is also a sandbox the Halo factory writes to.

The rest of the paragraph and the heading are unchanged. This follows the
plan exactly; nothing departs from it.

## Deviation from criterion 2 ("No other file changes")

This is the deviation the plan already names. The build changed no file
except `README.md`, but the branch also carries the story's plan folder
`stories/ELT-3/` (`approval.json` and `plan.md`, committed before the build,
plus this log, which the platform commits). The build can't keep that folder
off the branch. If it must not land, the reviewer can drop it before merging.

## Verification

- `git diff --stat main...HEAD` lists `README.md` (1 line changed, 1 added),
  `stories/ELT-3/approval.json` and `stories/ELT-3/plan.md`. No other path is
  listed.
- I read the diff: the first paragraph is still one paragraph and ends with
  the new sentence.
- Repo gate from `.factory/testing.md`: `pip install -q -e ".[test]" && pytest`
  ran in the turn's virtualenv (Python 3.14.6). The editable install worked,
  so the package still builds with the README as its `readme`, and the
  result was **159 passed**. The CI workflow runs on Python 3.12. CI's run at
  the head commit is the authoritative result.
- Security checklist: the change is prose only. It adds no secret, no ID
  number, no host and no dependency.

## Not verified

Nothing beyond the above. The README isn't rendered or read by any code or
test, so no further check applies.
