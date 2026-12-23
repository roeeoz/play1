# PLAY2-144 — QA-20261223-S1: the script prints the marmalade greeting

## Context
Epic PLAY2-143 adds one bash script, `qa/20261223-s1/greet.sh`, to `roeeoz/play1`. This story creates it with the plain greeting, `--help` and the rejection of unknown arguments (R1, R3, R4, R5). `--shout` belongs to PLAY2-145, which this story blocks. Until then, `--shout` is rejected like any other unknown argument.

## The change — `roeeoz/play1`
One new file, committed executable (`git add --chmod=+x` / mode 100755): **`qa/20261223-s1/greet.sh`**. It follows the style of `qa/qa-20261203-s1.sh`: `#!/usr/bin/env bash`, `set -euo pipefail`, a header comment naming PLAY2-144 / QA-20261223-S1, and `printf '%s\n'` for output.

Behaviour:
| Invocation | stdout | stderr | exit |
| --- | --- | --- | --- |
| no arguments | `Ahoy from the marmalade lighthouse 42\n` | — | 0 |
| `--help` (only argument) | `Usage: greet.sh — prints the marmalade greeting\n` (one line) | — | 0 |
| anything else (incl. `--shout`, an empty string, or 2+ arguments) | — | `greet.sh: unknown argument: <first arg>\n` (one line) | 2 |

Shape: `case "$#:${1-}"` or `if (($# == 0))` … `elif (($# == 1)) && [[ $1 == --help ]]` … `else` error to `>&2`, `exit 2`.

## Decisions
- The greeting text is copied from the story and PRD R1, which cite the PO's attachment `greeting-notes.md`. The attachment is not in the workspace, so the plan relies on that quote. The text ends with exactly one newline, as the PO answered.
- `--help` and the exit-2 rejection (R4, R5), plus "only the greeting on stdout" (R3), are in the published story. The approved PRD sources them to the PO's standing rule for scripts, which is not among the PO's chat messages. The plan follows the story.
- The help line does not mention `--shout`; PLAY2-145 updates it when it adds the option.
- More than one argument (e.g. `--help extra`, `x y`) is rejected with exit 2, so success always prints one fixed line. The story does not cover this case, and PLAY2-145 keeps the behaviour.
- No other file: no tests, no docs, no README entry (PO: "No other files").

## Tests
No test file — the PO excluded a test framework and extra files. The repo's gate (`test-gate: pytest`, `local-test-gate: pip install -q -e ".[test]" && pytest` in `.factory/testing.md`) is unaffected and must still pass. The build checks manually and records the results in the implementation log:
- `out=$(qa/20261223-s1/greet.sh); [ "$out" = 'Ahoy from the marmalade lighthouse 42' ]`, and `qa/20261223-s1/greet.sh | od -c` shows exactly one trailing `\n`, exit 0.
- `--help`: one line on stdout (`| wc -l` = 1), exit 0.
- `--shout`, `--bogus`, and `a b`: empty stdout, one line on stderr, exit 2.
- `git ls-files -s qa/20261223-s1/greet.sh` shows mode 100755.
- `pip install -q -e ".[test]" && pytest` passes.

## Left out
- `--shout` (PLAY2-145), other greetings, tests, docs.

## Departures from the story
- Rejecting more than one argument: the story does not say what happens, and the plan chooses exit 2 (see Decisions).
- The help and error wording are not fixed by the story; the plan picks them (above).
