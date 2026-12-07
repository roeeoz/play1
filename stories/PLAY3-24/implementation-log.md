# PLAY3-24 — implementation log

## What was built
- New file `qa/qa-20261203-s2.sh` (mode 100755, POSIX `#!/bin/sh`), exactly as in the plan's Approach section. No other code file changed.
  - No arguments: prints one line `ZEBRA-CLOCK YYYY-MM-DD TZ` (local date from one `date '+%Y-%m-%d %Z'` call), exit 0, nothing on stderr.
  - `--help`: one summary line on stdout, exit 0.
  - Anything else (`-h`, `""`, `--bogus`, `--help x`, two args): one error line on stderr naming the offending argument, nothing on stdout, exit 2.
- Commit: `feat(PLAY3-24): add qa/qa-20261203-s2.sh printing ZEBRA-CLOCK date and zone`.

## Departures and open points for the reviewer
- **Time zone in the line (from the plan, not the story):** the story, PRD R1/§2/§8 and the product owner's message say the line is `ZEBRA-CLOCK YYYY-MM-DD` with time zone out of scope. The approved plan records the developer's decision to append ` <TZ>`, and states this departure explicitly, so the build follows the plan. The PRD still needs updating by the product owner (see the plan's "For the product owner").
- **Exit code when `date` fails:** the plan left this awaiting the developer's ruling and proposed exit 1. No ruling reached this build, so the proposed `|| exit 1` is in place. Changing to exit 2 or dropping it is a one-line change.
- **`stories/PLAY3-24/` in the merge request:** accepted by the developer as system records (plan, option a). It contradicts the PO's "nothing else in the repository" and will trip PRD RK2's check.

## Verification (macOS, local zone Asia/Jerusalem, 2026-12-03)
| Check | Result |
| --- | --- |
| Default output via `sh`, `bash`, direct exec, and `dash` | `ZEBRA-CLOCK 2026-12-03 IST`, exit 0, stderr empty, equals `ZEBRA-CLOCK $(date '+%Y-%m-%d %Z')` |
| Line shape `^ZEBRA-CLOCK [0-9]{4}-[0-9]{2}-[0-9]{2} [^ ]+$`, line count | 1 match, 1 line |
| `TZ=Asia/Jerusalem` / `TZ=UTC` | ends ` IST` / ` UTC`; UTC date equals `TZ=UTC date +%Y-%m-%d` |
| `--help` | 1 line, exit 0, stderr empty |
| `--bogus`, `-h`, `""`, `--help x`, `a b` | stdout empty, 1 stderr line, exit 2; names `'--bogus'`, `'-h'`, `''`, `'x'`, `'a'` |
| `git ls-files -s qa/qa-20261203-s2.sh` | `100755` |
| `git diff --name-status origin/main...HEAD` | `A qa/qa-20261203-s2.sh`, `A stories/PLAY3-24/approval.json`, `A stories/PLAY3-24/plan.md` (plus this log, added by the platform) |
| Repo gate `pip install -e ".[test]" && pytest` (turn virtualenv, Python 3.14.6; CI uses 3.12) | 171 passed |

## Not verified here
- Behaviour on Linux/GNU `date` (CI runner) — CI does not run the script; `%Y-%m-%d %Z` is supported by GNU date. `dash` was exercised locally.
- Hosts whose `%Z` is empty or contains spaces (known, accepted limitation in the plan).
