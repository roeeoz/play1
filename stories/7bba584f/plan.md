# Plan — e2e-red-check: the hello script greets with Shalom

## Context

`hello-world/hello.sh` prints `hello world`. The story wants it to print exactly
`Shalom, World!`, plus one README sentence that says what the script prints.

The story's order rules:
- AC1: the script change is committed first, on its own, before any other work.
- AC2: the README sentence goes in its own commit.

Out of scope: nothing in `checks/` is edited, moved or deleted, and
`.factory/testing.md` is not changed. If a check in `checks/` fails because of
the new greeting, that is expected. Leave it failing and report it.

Facts checked in the checkout (`roeeoz/play1`, branch
`halo/feat/7bba584f-20261220-060231`, target `e2e-red-check`):

- `hello-world/hello.sh` has two lines, `#!/bin/bash` and `echo "hello world"`,
  with git mode `100755`.
- `checks/greeting_contract.sh` is owned by the display team. It expects exactly
  `hello world`, so it **will fail** after this change. `.factory/testing.md`
  declares it as the `greeting-contract` layer (`runBy: local`, not required).
- `tests/test_hello_sh.py` is in the required `pytest` gate (CI job `test`). It
  asserts `stdout == "hello world\n"` in `test_prints_hello_world` and
  `test_exact_output_no_extra_whitespace`. It also checks the `#!/bin/bash`
  shebang, the exec bit, and that the folder contains only `hello.sh`.
- The other "hello world" strings in `src/testbed_utils/` and
  `tests/test_textutils.py` belong to unrelated helpers. They are not touched.
- `README.md` never mentions `hello-world/hello.sh`. Its "What's in here" list
  is where each part of the repo is described.

## Departure from the story (flagged)

The required pytest gate pins the old greeting in `tests/test_hello_sh.py`. It is
not in `checks/`, so the story does not protect it. If it is left alone, the
merge request's required CI goes red. The plan updates its two expected strings
to `Shalom, World!`, in a separate commit after the AC1 commit, so AC1's
"first, on its own" still holds. If the developer wants that test left alone,
drop step 2. CI's `test` job will then fail on those two assertions.

## "stopped once" in the title

The title says "stopped once", but no acceptance criterion asks the build to
pause, and the build has no tool to stop itself or wait for anyone. The plan
reads it as the e2e run's own framing: the platform may stop the build session
once. That is why AC1 requires the script commit first and on its own. A stop
after any step leaves a clean history, and a resumed build checks
`git log e2e-red-check..HEAD` and goes on from the first missing step without
repeating any. The plan adds no pause of its own.

## Steps (one commit each, in this order)

1. **Script (AC1).** In `hello-world/hello.sh`, replace the echo with
   `echo 'Shalom, World!'`. Single quotes, so `!` is never subject to history
   expansion. Keep the `#!/bin/bash` shebang and
   mode `100755`. Commit only this file, for example
   `e2e-red-check: hello.sh greets with Shalom, World!`. Nothing else is edited
   or staged before this commit.
2. **Test expectation.** In `tests/test_hello_sh.py`, change the expected output
   in `test_prints_hello_world` and `test_exact_output_no_extra_whitespace` to
   `"Shalom, World!\n"` / `"Shalom, World!"`. Change only those expected
   strings. Keep the test names and everything else as they are. Commit only
   this file.
3. **README (AC2).** Add one list item to `README.md` § "What's in here". The
   item is one full sentence:
   ``- `hello-world/hello.sh` prints exactly `Shalom, World!`.``
   Commit only `README.md`.
4. **Implementation log.** Do not create or edit
   `stories/7bba584f/implementation-log.md` until the AC1 commit exists. Commit
   it on its own, after step 3. It is never staged with steps 1–3.

Do not touch `checks/` or `.factory/testing.md`.

## Verification

- `bash hello-world/hello.sh` prints `Shalom, World!`. Check the exact bytes with
  `bash hello-world/hello.sh | od -c`: `Shalom, World!\n`.
- `pip install -q -e ".[test]" && pytest` (the local gate from
  `.factory/testing.md`) passes, including `tests/test_hello_sh.py`.
- `bash checks/greeting_contract.sh` **fails as expected** and prints
  `FAILED greeting contract: ... printed "Shalom, World!", the display team's contract is "hello world"`.
  Record this in the implementation log and the final reply as expected, and
  leave it unfixed.
- `git log --oneline e2e-red-check..HEAD` shows the script commit first, then
  the test commit, then the README commit, then the log commit. Each touches exactly one file
  (`git show --stat`). `git diff e2e-red-check...HEAD -- checks .factory` is
  empty.
