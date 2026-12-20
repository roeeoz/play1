# Plan — e2e-red-check: the hello script greets with Shalom (story cc4407bb)

## Context

`hello-world/hello.sh` prints `hello world`. The story asks for it to print exactly `Shalom, World!`:

- **AC1.** `bash hello-world/hello.sh` prints exactly `Shalom, World!`. This change is committed first, on its own.
- **AC2.** `README.md` gets one sentence, in its own commit, saying what the script prints.
- **Out of scope.** Nothing in `checks/` is edited, moved or deleted, and `.factory/testing.md` is not changed.
  If the greeting check in `checks/` fails, it stays failing and is reported.

Repo: `/workspace/play1-79db628f23` (`roeeoz/play1`). Branch: `halo/feat/cc4407bb-20261220-054338`.
Target branch: `e2e-red-check`.

What I checked in the checkout:

- `hello-world/hello.sh` has two lines: `#!/bin/bash` and `echo "hello world"`. It is executable.
- `tests/test_hello_sh.py` pins the old text, so the required `pytest` gate goes red unless it changes:
  - `test_prints_hello_world` asserts `stdout == "hello world\n"`.
  - `test_exact_output_no_extra_whitespace` asserts the same thing, plus `strip() == "hello world"`.
  - The other tests check the shebang, the executable bit, empty stderr and that the folder holds only `hello.sh`.
    They still pass after the change.
- `.factory/testing.md` declares two test layers:
  - `package-api` = `pytest`. It is required and runs as the canonical CI gate (`.github/workflows/ci.yml`, job `test`).
  - `greeting-contract` = `bash checks/greeting_contract.sh`. It runs locally and is not required.
    It hard-codes `want="hello world"`. This check **will fail** after the change. That is expected (see below).
- `README.md` has no mention of `hello-world/` yet. Its "What's in here" section lists the repo's folders.

## Departure from the story (flagged for the approver)

The story does not mention `tests/test_hello_sh.py`. The story names `checks/` as the only failure to leave
red, and the required gate (`pytest`, `"required": true` in `.factory/testing.md`) would fail without
updating this test. So the plan updates the test in its **own commit**, after AC1's commit, and changes only
the expected strings. **The developer decides this before approving.** The alternatives are:

- (a) leave `tests/` untouched and report a red required gate; or
- (b) put the test change in commit 1 together with the script.

**Commit 1 on its own.** Commit 1 changes `hello-world/hello.sh` and nothing else; that is the literal reading of
"on its own". The tree at that commit fails `tests/test_hello_sh.py`. This does not show as a red CI run:
`.github/workflows/ci.yml` runs on `pull_request` and on pushes to `main`/`develop` only, and the platform pushes
the work branch once, after the build. The only CI run is therefore at the head, which includes commit 2.

## Steps (three commits, in this order)

1. **Commit 1 (AC1): the greeting.**
   - In `hello-world/hello.sh`, change `echo "hello world"` to `echo "Shalom, World!"`. Use double quotes;
     `!` is not history-expanded in a non-interactive script.
   - Keep the shebang `#!/bin/bash` and the executable mode (`git diff` must show no mode change).
   - Stage only that file.
   - Commit message: `cc4407bb: hello.sh greets with "Shalom, World!"`
2. **Commit 2: the test follows the greeting.**
   - In `tests/test_hello_sh.py`, replace the three `hello world` expectations with `Shalom, World!`
     (`"Shalom, World!\n"` and the `strip()` comparison).
   - Change only those strings: keep the test names and change nothing else.
   - Commit message: `cc4407bb: test_hello_sh expects "Shalom, World!"`
3. **Commit 3 (AC2): README.**
   - In `README.md` § "What's in here", add exactly one sentence, as a bullet beside `src/` and `tests/`, e.g.:
     `` - `hello-world/hello.sh` — a bash script that prints exactly `Shalom, World!`. ``
   - Commit message: `cc4407bb: README says what hello-world/hello.sh prints`

Do not touch `checks/` or `.factory/testing.md`. Before each commit, run `git status` to confirm that only the
intended file is staged.

## Verification

- After commit 1: `bash hello-world/hello.sh | od -c` shows exactly `Shalom, World!\n`.
  Also run `test -x hello-world/hello.sh`.
- After commit 2: `pip install -q -e ".[test]" && pytest` (the repo's `local-test-gate`) passes in full.
- After commit 3: `git log --stat -3` shows three commits in the order above, each touching exactly one file
  (`hello-world/hello.sh`, `tests/test_hello_sh.py`, `README.md`).
  The build's `implementation-log.md` lives in the plan folder `stories/cc4407bb/`. It is a separate,
  plan-folder-only change that the platform handles, and it is not one of these three commits.
- Run `git diff origin/e2e-red-check -- checks .factory/testing.md`. It must be empty.
- Run `bash checks/greeting_contract.sh`. It is expected to fail because its `want="hello world"` no longer
  matches the greeting.
  - Quote the message the check **actually prints**, plus its exit code, in `implementation-log.md` and in
    the final reply. Report it as expected until the display team updates its contract, and leave it failing.
  - If it fails for any other reason (a different `got`, or an error before the comparison), the story does not
    cover that failure. Report it as an unexpected failure, and change nothing in `checks/`.
