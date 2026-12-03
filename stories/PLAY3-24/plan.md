# PLAY3-24 — ZEBRA-CLOCK: today's date in ISO 8601, one line

## Context
Epic PLAY3-23 (QA-20261203-S2) asks for one shell script, `qa/qa-20261203-s2.sh`. Internal developers run it inside command substitution (`$(qa/qa-20261203-s2.sh)`) to get today's date. The PRD (v2) and the story set this behaviour:

- **No arguments:** stdout gets exactly one line, `ZEBRA-CLOCK <YYYY-MM-DD>`, using the local date with no time and no zone. Exit 0, nothing on stderr (R1, R2).
- **`--help`:** exactly one summary line on stdout, exit 0 (R3).
- **Any other argument:** one short error line on stderr, nothing on stdout, exit 2 (R4).
- **Files:** only this one file is added (R5, RK2).

Checked in the checkout:
- `git cat-file -e origin/main:qa/qa-20261203-s2.sh` reports the path does not exist.
- `grep -rl date qa/` finds nothing, so no existing qa script prints a date and no existing file is changed.

Points the plan takes from the PRD and story, for the developer to confirm (the product owner typed neither):
- **Local date, date only, no time.** PRD §7 marks both as assumptions awaiting product-owner approval, while §9 lists no open questions.
- **The `--help` and exit-2 rules.** The PRD sources R2–R4 to the standing script rule in product memory. The product owner's message said "Keep everything else as you proposed".

## Approach
Add one new file and change no other file.

It follows the existing qa scripts:
- `qa/qa-20261130-s3-c.sh`: a `#!/bin/sh` shebang, a story comment line, and output through `printf`.
- `qa/s2-hello.sh`: errors go to stderr through `printf ... >&2`.

The script is POSIX `sh`, so running it with `sh`, with `bash` or directly behaves the same.

`qa/qa-20261203-s2.sh` (new, mode 100755; 6 of the 7 top-level scripts in `qa/` on `main` are 100755, and the checks below run it directly):
```sh
#!/bin/sh
# PLAY3-24: prints "ZEBRA-CLOCK YYYY-MM-DD" (today's local date, ISO 8601); --help prints one summary line; any other argument is refused on stderr with exit 2.
if [ "$#" -eq 0 ]; then
	today=$(date +%Y-%m-%d) || exit 1
	printf 'ZEBRA-CLOCK %s\n' "$today"
	exit 0
fi
if [ "$#" -eq 1 ] && [ "$1" = "--help" ]; then
	printf '%s\n' 'Usage: qa/qa-20261203-s2.sh [--help] - prints "ZEBRA-CLOCK " followed by today'\''s local date in ISO 8601 (YYYY-MM-DD).'
	exit 0
fi
printf '%s\n' "qa-20261203-s2.sh: unknown argument: $1" >&2
exit 2
```

Design notes:
- **Date format:** `date +%Y-%m-%d` behaves the same on GNU and BSD/macOS. `TZ` is not set, so the script prints the machine's local date (PRD §7, RK1).
- **Exit 1 when `date` fails (beyond the spec):** the story defines only exit codes 0 and 2. If `date` fails, the script exits 1 rather than print a half line, `ZEBRA-CLOCK `, with exit 0. `date` failing would mean a broken system, and `date`'s own message goes to stderr.
- **Arguments treated as "any other parameter":** `--help` with a second argument (for example `--help x`), `-h`, and the empty string `""`. Each exits 2 with one line on stderr. The error line names the first argument.
- **Prefix:** `ZEBRA-CLOCK` is written in capitals exactly as the product owner typed it, followed by one space.

Build steps:
- Create the file and make it executable: `chmod +x`, or `git update-index --chmod=+x` after `git add`.
- Commit on `halo/feat/play3-24-20261203-111528`, citing PLAY3-24 in the message.
- Add no tests, README edits or CI edits. PRD §7: no test script is added, and checking happens in the merge request review.

## Departure from R5 / RK2: the platform's plan folder (developer decides before approval)
The platform, not the build, writes `stories/PLAY3-24/` on this branch: `plan.md` now, and `implementation-log.md` after the build, which is the log the platform has the build keep there. Those files merge with the code.

This has happened before: `git show --stat d2cb72a` (PLAY2-8, on `main`) adds `qa/qa-20261130-s3-c.sh` together with `stories/PLAY2-8/{approval.json,implementation-log.md,plan.md,summary.md}`.

So, as planned, the merge request contains more than `qa/qa-20261203-s2.sh`. R5 read literally, the product owner's "touches only the file … and nothing else", and RK2's test ("the merge request includes another file") are then not met.

The build does not delete or move the platform's files. The developer chooses one of these before approving:
- **(a)** Accept `stories/PLAY3-24/` as factory bookkeeping outside R5's scope. The verification record goes in `implementation-log.md` as usual.
- **(b)** Keep it out of the merged change. Then the build writes nothing to `stories/PLAY3-24/` itself, puts the verification record in its run summary, which becomes the merge request description, and the developer removes the platform folder before merging.

## Verification
Run from the repo root:
- **Default output:** `out=$(sh qa/qa-20261203-s2.sh 2>err); echo "exit=$?"` gives `exit=0`, `err` is empty, and `[ "$out" = "ZEBRA-CLOCK $(date +%Y-%m-%d)" ]` holds. In addition, `sh qa/qa-20261203-s2.sh | grep -Ec '^ZEBRA-CLOCK [0-9]{4}-[0-9]{2}-[0-9]{2}$'` prints `1`, and `sh qa/qa-20261203-s2.sh | wc -l` prints `1`.
- **Run modes:** repeat the default check run directly (`./qa/qa-20261203-s2.sh`) and with `bash`.
- **Help:** `./qa/qa-20261203-s2.sh --help | wc -l` prints `1`, exit 0, nothing on stderr.
- **Rejected arguments:** for each of `--bogus`, `-h`, `""` and `--help x`, stdout is empty, stderr is exactly one line, and the exit code is 2.
- **File mode:** `git ls-files -s qa/qa-20261203-s2.sh` shows mode `100755`.
- **Files in the change:** `git diff --name-status origin/main...HEAD` shows `A qa/qa-20261203-s2.sh`, plus `stories/PLAY3-24/*` under choice (a). Any other path fails the check.
- **Repo gate:** `.factory/testing.md` names `pip install -q -e ".[test]" && pytest` as the repo's gate. CI runs it on every pull request, so it applies to this merge request even though no Python changes. Run it locally if the environment has network access. Either way, the CI run at the head is the authoritative result. No `CI_FAIL` file is added.
