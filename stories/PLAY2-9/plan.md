# PLAY2-9 — QA-20261130-S3 D: script prints `d s3`

## Context
QA needs a script `qa/qa-20261130-s3-d.sh` that prints `d s3`. It follows on from PLAY2-8 (the C script, `qa/qa-20261130-s3-c.sh`, already on this branch). The story allows exactly one new file.

## Change
Add one file, **`qa/qa-20261130-s3-d.sh`**, written the same way as the existing `qa/qa-20261130-s3-c.sh`:

```sh
#!/bin/sh
# Prints "d s3"; the QA-20261130-S3 D script (PLAY2-9).
printf 'd s3\n'
```

- Use POSIX `sh`, a header comment that names the ticket, and `printf` with a trailing newline. This matches the sibling scripts.
- Make the file executable (`chmod +x`). This is optional, because the acceptance check runs it with `bash`.
- Change no other files: no README, test or CI edits.

## Verification
- `bash qa/qa-20261130-s3-d.sh; echo "exit=$?"` → prints `d s3`, then `exit=0`.
- `[ "$(bash qa/qa-20261130-s3-d.sh)" = "d s3" ]` succeeds.
- `git diff --name-status main...HEAD -- . ':!stories'` shows only the new script added in this story's commit. The platform's plan folder `stories/PLAY2-9/` does not count.
- `sh -n` / `shellcheck` (if available) on the file report no issues.
