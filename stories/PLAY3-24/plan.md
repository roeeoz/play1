# PLAY3-24 — ZEBRA-CLOCK: today's date (ISO 8601) and local time zone, one line

## Context
Epic PLAY3-23 (QA-20261203-S2) asks for one shell script, `qa/qa-20261203-s2.sh`. Internal developers run it inside command substitution (`$(qa/qa-20261203-s2.sh)`) to get today's date.

The script's behaviour, from the PRD (v2), the story, and the developer's decisions in chat:
- **No arguments:** stdout gets exactly one line, `ZEBRA-CLOCK <YYYY-MM-DD> <TZ>`, for example `ZEBRA-CLOCK 2026-12-03 IST`. The date is the local date with no time. `<TZ>` is the local time zone abbreviation. Exit 0, and nothing on stderr (R1 as amended below, R2).
- **`--help`:** exactly one summary line on stdout, exit 0 (R3).
- **Any other argument:** one short error line on stderr, nothing on stdout, exit 2 (R4).
- **Files:** only `qa/qa-20261203-s2.sh` is added as code (R5, RK2). The platform's `stories/PLAY3-24/` folder is accepted, as described below.

Developer decisions, settled:
- The date is local and has no time of day (confirms PRD §7).
- The standing script rule applies: `--help` prints one line, and any other argument exits 2 (confirms R3, R4).
- `stories/PLAY3-24/` merges as system records (option a, below).
- The output adds the time zone: after the date, one space and the local time zone abbreviation.

Checked on `origin/main` (now at `8f4843b`, which includes PLAY3-19):
- `qa/qa-20261203-s2.sh` does not exist.
- `git grep date origin/main -- qa/` finds nothing, so no existing file is changed.

## Departure from the story, the PRD and the product owner's text: time zone in the output
The developer asked for the time zone abbreviation after the date. Everything written before that says otherwise:
- The story lists "אזור זמן" (time zone) as out of scope.
- PRD R1 and its leading indicator in §2 define the line as exactly `ZEBRA-CLOCK`, a space and `YYYY-MM-DD`. PRD §8 excludes printing a time zone.
- The product owner typed "starts with the word ZEBRA-CLOCK, followed by a space and then the ISO date".

The plan follows the developer. The merge request's acceptance check is the amended format, not the PRD's leading indicator (PRD §2) or R1, which is marked "Must — this is the whole purpose of the epic".

Notes on this format:
- The abbreviation is not part of ISO 8601. The date part stays ISO 8601, and the full line is no longer a pure ISO value.
- The abbreviation is whatever the system's zone data gives for `%Z`. For `Asia/Jerusalem` that is `IST` in winter and `IDT` in summer, and for `UTC` it is `UTC`. Some zones have no letter abbreviation and print a numeric form such as `+03`. The script prints exactly what `%Z` gives, as the developer asked, with no fallback of its own.
- **Known limitation, accepted:** on a host whose `%Z` is empty, the line ends in a trailing space. On a host whose `%Z` contains spaces, the line has more than three fields. Neither case occurs with standard zone data (macOS, or Ubuntu with tzdata).

## Approach
Add one new file and change no other file.

The script follows the existing qa scripts. It uses POSIX `#!/bin/sh` like `qa/qa-20261130-s3-c.sh`, and it sends errors to stderr through `printf ... >&2` like `qa/s2-hello.sh`. Plain `sh` behaves the same whether it is run with `sh`, with `bash` or directly.

`qa/qa-20261203-s2.sh` (new, mode 100755). `git ls-tree origin/main qa/` lists 8 top-level script files, and 7 of them are 100755:
```sh
#!/bin/sh
# PLAY3-24: prints "ZEBRA-CLOCK YYYY-MM-DD TZ" (today's local date in ISO 8601, then the local time zone abbreviation); --help prints one summary line; any other argument is refused on stderr with exit 2.
if [ "$#" -eq 0 ]; then
	now=$(date '+%Y-%m-%d %Z') || exit 1
	printf 'ZEBRA-CLOCK %s\n' "$now"
	exit 0
fi
if [ "$#" -eq 1 ] && [ "$1" = "--help" ]; then
	printf '%s\n' 'Usage: qa/qa-20261203-s2.sh [--help] - prints "ZEBRA-CLOCK " followed by today'\''s local date in ISO 8601 (YYYY-MM-DD) and the local time zone abbreviation.'
	exit 0
fi
if [ "$1" = "--help" ]; then
	bad=$2
else
	bad=$1
fi
printf '%s\n' "qa-20261203-s2.sh: unknown argument: '$bad'" >&2
exit 2
```

Design notes:
- **One `date` call:** the date and the zone come from a single `date` call, so they cannot disagree across midnight or a DST change. `%Y-%m-%d` and `%Z` are supported by both GNU and BSD/macOS `date`. `TZ` is not set, so both come from the machine's local settings.
- **Exit code when `date` fails (beyond the spec; awaiting the developer's ruling):** the story defines only exit codes 0 and 2. The developer said they will decide this, and the build waits for that ruling. The plan proposes exit 1. The other options are exit 2, or dropping `|| exit 1`, which would let a failed `date` print a half line with exit 0. Reasons for 1:
  - It never prints a half line, `ZEBRA-CLOCK `, with exit 0.
  - Exit 2 stays reserved for bad calls, as the story uses it.
  - It matches the repo: `qa/s2-hello.sh`, `qa/s2-hello-test.sh` and `qa/20261110-s3/test_hello.sh` use 1 for failures, and only `qa/qa-20261203-s1.sh` uses 2, for a usage error.

  The build applies whichever option the developer rules. Each is a one-line change. Reviewers: this is the only exit code the story does not name.
- **Arguments treated as "any other parameter":** `-h`, the empty string `""`, and `--help` followed by anything (for example `--help x`). Each exits 2 with one line on stderr. The error names the argument that is actually wrong: for `--help x` it names `'x'`, not `--help`. The quotes make an empty argument visible as `''`.
- **Prefix:** `ZEBRA-CLOCK` is written in capitals exactly, followed by one space.

Build steps:
- Create the file and make it executable: `chmod +x`, or `git update-index --chmod=+x` after `git add`.
- Commit on `halo/feat/play3-24-20261203-111528`, citing PLAY3-24 in the message.
- Add no tests, README edits or CI edits. PRD §7: no test script is added, and checking happens in the merge request review.

## The platform's plan folder (developer decision: a)
The platform writes `stories/PLAY3-24/` on this branch: `plan.md`, and `implementation-log.md` after the build. Those files merge with the code, as `stories/PLAY2-8/` did in `d2cb72a` and `stories/PLAY3-19/` did in `8f4843b`. The developer accepted the folder as system records outside R5. The build writes its verification record in `implementation-log.md` as usual.

This overrides the product owner's "touches only the file qa/qa-20261203-s2.sh and nothing else in the repository". The merge request will also include `stories/PLAY3-24/`, so PRD RK2's reviewer check ("the merge request includes another file") will flag it. The merge request description should say that the folder was accepted by the developer. See also "For the product owner" below.

## For the product owner (outside this build)
The developer's rulings settle the build, but they leave the PRD (Confluence, version 2) out of step with what ships. The developer should raise these with the product owner. No action in this build makes these changes.
1. **Time zone in the line:** PRD R1, its §2 leading indicator and its §8 still describe `ZEBRA-CLOCK YYYY-MM-DD` with no zone. The PRD needs updating to `ZEBRA-CLOCK YYYY-MM-DD TZ`, or the product owner reverses the change.
2. **Local date:** PRD §7 marks "local date, not UTC" and "date only" as awaiting product-owner approval. The developer confirmed both for the build; the product owner has not.
3. **`stories/PLAY3-24/` in the merge request:** this goes against the product owner's "nothing else in the repository" and PRD R5. RK2's check will flag it.
4. **Standing script rule:** R2–R4 come from product memory, not from this epic's messages. The developer confirmed they apply.

## CI impact (checked against `.github/workflows/ci.yml` and `tests/`)
Nothing in this plan should turn CI red. CI has two jobs, `test` (`pip install -e ".[test]"`, then `pytest`) and `gate` (fails only if `CI_FAIL` exists at the repo root).
- **`pytest` won't see the new files:** `pyproject.toml` sets `testpaths = ["tests"]`, so neither the script nor `stories/PLAY3-24/` is collected. The plan adds no test.
- **No test scans `qa/` or `stories/`:**
  - Each qa test pins one script by path (`test_qa_20261109_s1_a.py`, `test_qa_s3_greeting.py`, `test_qa_20261203_s1.py`).
  - The only folder-listing test, `test_folder_contains_only_hello_sh`, pins `hello-world/`.
  - The only `rglob`, in `test_play1_cli.py`, walks `src/`.
- **No `CI_FAIL` is added.**
- **The remaining risk is extra files.** A stray file committed by accident (for example under `hello-world/` or `src/`) could break those tests. The build stages only `qa/qa-20261203-s2.sh` by name, and the files-in-change check below would catch anything else.
- **CI doesn't exercise the script:** no test runs it, so CI doesn't prove the script's behaviour. The local checks below do.

## Answers to the developer's questions (recorded for the reviewer)
- **CI runner:** both jobs use `runs-on: ubuntu-latest`. No step sets `shell:`, `TZ` or a container, so `run:` steps use `bash`. From GitHub's runner image, not the repo: `/bin/sh` is `dash`, `date` is GNU coreutils, and the time zone is UTC. There `%Z` prints `UTC`, not `IST`, but CI never runs the script anyway.
- **qa scripts versus the `--help` rule:** none of the 11 files under `qa/` follows it. Exit codes, read from the source:

| Script | Exit codes | `--help` |
|---|---|---|
| `qa/20261109-s1/a.sh`, `qa/20261110-s3/hello.sh`, `qa/qa-20261130-s3-c.sh`, `qa/qa-20261130-s3-hello.sh`, `qa/s3-a.sh`, `qa/s3-hello.sh` | 0 always; ignore arguments | normal output, exit 0 |
| `qa/qa-20261130-s4-hello.sh` (no shebang, 100644, run with `bash`) | 0; ignores arguments | normal output, exit 0 |
| `qa/qa-20261203-s1.sh` | 0; 2 with no argument (usage on stdout) | prints `--HELP`, exit 0 |
| `qa/s2-hello.sh` | 0; 1 for an empty or missing name (stderr) | prints `Hello, --help!`, exit 0 |
| `qa/20261110-s3/test_hello.sh`, `qa/s2-hello-test.sh` (test harnesses) | 0 pass; 1 fail or setup failure | runs the test |

- **What could make CI red:** see "CI impact" above.

## Verification
Run from the repo root:
- **Default output:** `out=$(sh qa/qa-20261203-s2.sh 2>err); echo "exit=$?"` gives `exit=0`, `err` is empty, and `[ "$out" = "ZEBRA-CLOCK $(date '+%Y-%m-%d %Z')" ]` holds. Because this check calls `date` a second time, it can also fail if the two calls straddle midnight or a DST change; re-run it if so.
- **Line shape:** `sh qa/qa-20261203-s2.sh | grep -Ec '^ZEBRA-CLOCK [0-9]{4}-[0-9]{2}-[0-9]{2} [^ ]+$'` prints `1`, and `sh qa/qa-20261203-s2.sh | wc -l` prints `1`.
- **Fixed zones:** `TZ=Asia/Jerusalem sh qa/qa-20261203-s2.sh` ends in ` IST` (in December). `TZ=UTC sh qa/qa-20261203-s2.sh` ends in ` UTC`, and its date equals `TZ=UTC date +%Y-%m-%d`.
- **Run modes:** repeat the default check run directly (`./qa/qa-20261203-s2.sh`) and with `bash`.
- **Help:** `./qa/qa-20261203-s2.sh --help | wc -l` prints `1`, exit 0, nothing on stderr.
- **Rejected arguments:** for each of `--bogus`, `-h`, `""` and `--help x`, stdout is empty, stderr is exactly one line, and the exit code is 2. For `--help x`, the error names `'x'`.
- **File mode:** `git ls-files -s qa/qa-20261203-s2.sh` shows mode `100755`.
- **Files in the change:** `git diff --name-status origin/main...HEAD` shows only `A qa/qa-20261203-s2.sh` and `stories/PLAY3-24/*`. Any other path fails the check. Record the output in `implementation-log.md`.
- **Repo gate:** `.factory/testing.md` names `pip install -q -e ".[test]" && pytest` as the repo's gate, and CI runs it on every pull request. The repo's `.factory/testing.md` also lists it as the local gate, so run it locally when the environment has network access. The files it creates (`*.egg-info/`, `.pytest_cache/`, `__pycache__/`) are all in `.gitignore`. Stage only `qa/qa-20261203-s2.sh` by name, never `git add -A`. The CI run at the head is the authoritative result either way. No `CI_FAIL` file is added.
