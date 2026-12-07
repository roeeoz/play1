# PLAY2-134 — QA-20261207-S3 A: write qa/qa-20261207-s3.md

## Context
The story asks for a new markdown file `qa/qa-20261207-s3.md` in `roeeoz/play1`, with no other file changed. Its lines come from three sources, quoted verbatim:

| Line | Source | Exact text of the source |
|---|---|---|
| 1 | Story description | "Its first line must be exactly `# QA-20261207-S3`." |
| 2 | Jira comment, Roee Oz, 2026-12-07 13:06 UTC (the only comment) | "Requirement for this story: the file's second line must be exactly `comment-ack S3`." |
| 3 | Jira attachment `qa-20261207-s3-requirements.txt` (121 bytes; the only attachment; downloaded for this run to `/tmp/halo-jira-27a4f022625ee737/01-qa-20261207-s3-requirements.txt`) | "QA-20261207-S3 requirements (attachment)" / (blank) / "The file qa/qa-20261207-s3.md: its third line must be exactly `attach-ack S3`." |

That is the attachment's entire content. None of the three sources asks for any line beyond these three, and they don't conflict. The approver can check line 3 on the attachment in Jira. The file does not exist on the branch yet.

## Change
Create `qa/qa-20261207-s3.md` with exactly these three lines and a trailing newline:

```
# QA-20261207-S3
comment-ack S3
attach-ack S3
```

Use LF line endings. Add no blank lines, no other content and no trailing whitespace. Commit only this file, on the work branch `halo/feat/play2-134-20261207-130742`, with a message that starts with `PLAY2-134:`. That branch is where the factory delivers work: the platform pushes it and opens the merge request. The build does neither.

## Conflict for the developer: the factory's plan folder
The story says "Touch no other file" and "No other file changes". The platform, not the build, also commits the story's plan folder to this same work branch: `stories/PLAY2-134/plan.md`, `approval.json` and `implementation-log.md`. That is how every earlier factory story landed. For example, the PLAY3-19 merge `8f4843b` contains the commits "docs(PLAY3-19): plan", "plan approved" and "implementation log", and `stories/PLAY3-19/` is on `main`. So the merge request will show those files next to `qa/qa-20261207-s3.md`. The build cannot keep them out, because the platform writes them. Read literally, this conflicts with "No other file changes". The developer decides whether to accept this as factory bookkeeping or to handle it another way, for example by dropping the folder before merging.

## Verification
- `cat -A qa/qa-20261207-s3.md` shows exactly `# QA-20261207-S3$`, `comment-ack S3$`, `attach-ack S3$`, with no `^M`.
- `wc -l qa/qa-20261207-s3.md` gives `3`.
- `git diff --stat main...HEAD`, with no exclusions, lists `qa/qa-20261207-s3.md` plus only whatever the platform has written under `stories/PLAY2-134/` (see the conflict above). Anything else is a failure.
- `git status --porcelain` is clean after the commit.
- Repo gate (`.factory/testing.md`; the factory runs each repo's tests before it finishes): `pip install -q -e ".[test]" && pytest` must still pass. The artifacts it creates (`*.egg-info/`, `.pytest_cache/`, `__pycache__/`) are already in `.gitignore`, so they cannot enter the commit. The `git status` check above confirms this.
