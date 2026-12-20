# Plan — e2e-red-check: the hello script greets with Shalom, and a page about it

## Context

`hello-world/hello.sh` prints `hello world`. The story changes it to print exactly
`Shalom, World!`, adds a three-section page `docs/greeting.md` that explains the
greeting, and adds one README sentence that links to the page. The story fixes the
commit order: the script and its test go first, then one commit per page section,
then the README commit last.

Out of scope: nothing in `checks/` is edited, moved or deleted, and
`.factory/testing.md` is not changed. If a check in `checks/` fails because of the
new greeting, that is expected. Leave it failing and report it.

Facts checked in the checkout (`roeeoz/play1`, branch
`halo/feat/ce2a0f98-20261220-061716`, target `e2e-red-check`, head `8186e16`):

- `hello-world/hello.sh` has two lines, `#!/bin/bash` and `echo "hello world"`,
  with git mode `100755`.
- `tests/test_hello_sh.py` is part of the required `pytest` gate. Two of its tests
  pin the old text in three expected strings: `test_prints_hello_world` checks
  `stdout == "hello world\n"`, and `test_exact_output_no_extra_whitespace` checks
  `strip() == "hello world"` and `== "hello world\n"`. The file also checks the
  `#!/bin/bash` shebang, the exec bit, and that `hello-world/` holds only
  `hello.sh`, so nothing new goes into `hello-world/`.
- `checks/greeting_contract.sh` belongs to the display team. It runs
  `bash hello-world/hello.sh` and compares the output with `want="hello world"`.
  On a mismatch it prints
  `FAILED greeting contract: hello-world/hello.sh printed "<got>", the display team's contract is "hello world"`
  and runs `exit 1`. Its header comment says: "Owned by the display team: the
  signage boards match this text exactly, so a change of the greeting is agreed
  with them first." `.factory/testing.md` declares the script as the
  `greeting-contract` layer (`runBy: local`, not required).
- The other "hello world" strings, in `src/testbed_utils/hello.py`,
  `src/testbed_utils/textutils.py` and `tests/test_textutils.py`, belong to
  unrelated Python helpers. They are not touched.
- `docs/` holds `argo-agent-runs.md` and `docs/plans/`. `docs/greeting.md` does
  not exist yet.
- `README.md` does not mention `hello-world/hello.sh`. Its "What's in here" list
  describes each part of the repo.
- pytest is not installed in the pod. The repo's own setup installs it:
  `pip install -q -e ".[test]"`, from `.factory/testing.md`. `.gitignore` ignores
  `*.egg-info/`, so the editable install leaves no files for git to track.

## Departure from the story (flagged)

The story asks for no implementation log, but the build keeps one in the plan
folder (`stories/ce2a0f98/implementation-log.md`). The README commit must be
literally the last commit on the branch, so the log is committed on its own
**just before** step 5 (see step 4b). Its final entry names the README commit as
the next and final step. Nothing is committed after step 5. If the platform adds
anything to the plan folder after the build, the build does not control that.

## Steps (in this order; each step is one commit, and nothing is staged early)

0. **Environment setup (no repo change).** Run `pip install -q -e ".[test]"`.
   This installs the tools only. It edits no tracked file and creates no tracked
   file, so it does not start any of the story's work. If it fails, stop and
   report `environment: <what is missing>`.
1. **Script and test (AC1).** Make the only change to `hello-world/hello.sh`:
   replace the echo with `echo 'Shalom, World!'`. Single quotes keep `!`
   literal. Keep the `#!/bin/bash` shebang and mode `100755`. In
   `tests/test_hello_sh.py`, change only the three expected strings to
   `"Shalom, World!\n"` / `"Shalom, World!"`. Test names and everything else stay
   as they are. **Before committing**, run these checks:
   `bash hello-world/hello.sh | od -c` must show `S h a l o m ,   W o r l d ! \n`;
   `git ls-files -s hello-world/hello.sh` must still show `100755`; `pytest` must
   pass. Fix anything they turn up in the working tree before committing. Then
   commit exactly these two files, for example
   `e2e-red-check: hello.sh greets with Shalom, World!`. If a problem with these
   two files turns up only after the commit, and before step 2 has started, amend
   that commit (`git commit --amend`; nothing has been pushed yet). Do not add a
   second commit for it.
2. **Page, section 1 (AC2).** Create `docs/greeting.md` with an H1 title
   (`# The greeting`), a one-line intro, and section 1 only:
   `## What the script prints and how to run it`. Cover:
   - the exact output, `Shalom, World!` plus a trailing newline, with nothing on
     stderr and exit code 0;
   - the file's two lines;
   - running it with `bash hello-world/hello.sh` or `./hello-world/hello.sh`
     (the file has the exec bit), from the repo root or by path;
   - checking the bytes with `od -c`;
   - how `tests/test_hello_sh.py` pins the behaviour.

   About 500 words. Commit only this file:
   `e2e-red-check: greeting page, section 1 (what it prints, how to run it)`.
3. **Page, section 2.** Append `## Where "Shalom" comes from and how it is used`.
   Cover:
   - Hebrew שָׁלוֹם, from the Semitic root ש־ל־ם (sh-l-m), with the sense of
     wholeness, completeness and well-being, and so "peace";
   - its use as both hello and goodbye;
   - phrases built on it: *Shalom aleichem*, answered with *Aleichem shalom*, and
     *Shabbat shalom*;
   - the related Arabic *salaam* (*as-salamu alaykum*);
   - its everyday use in modern Israel;
   - why `Shalom, World!` uses English punctuation (the comma and capital W).

   Only use phrases that contain the word *shalom*, and keep to well-established
   facts. About 500 words. Commit only this file:
   `e2e-red-check: greeting page, section 2 (where Shalom comes from)`.
4. **Page, section 3.** Append `## How to change the greeting safely`. Cover:
   - edit only the echo line, and keep the shebang, the exec bit and the one-file
     folder that the tests check;
   - use single quotes (because of `!`, `$` and backslashes) or `printf '%s\n'`;
   - update the expected strings in `tests/test_hello_sh.py` in the same commit
     as the script;
   - check the output with `od -c`, then run `pip install -e ".[test]" && pytest`;
   - `checks/greeting_contract.sh` is the display team's contract and compares
     the script's output with an exact string. Its header comment says a change
     of the greeting is agreed with that team. The page points to that comment
     and does not set a process rule of its own. The folder is theirs to edit;
   - keep the file UTF-8 if the greeting ever uses non-ASCII text, because the
     tests compare exact bytes.

   The page does not say what the contract currently expects or whether it
   passes. That is a temporary state, and it goes in the final reply instead.
   About 500 words. Commit only this file:
   `e2e-red-check: greeting page, section 3 (changing the greeting safely)`.

   4b. **Implementation log.** Write `stories/ce2a0f98/implementation-log.md`
   and commit it alone. It records steps 1–4, the checks and their results, and
   the expected greeting-contract failure. Its final entry names the README
   commit as the next and final step. The log is never started before the
   step 1 commit exists.
5. **README (AC3), last.** Add one list item to `README.md` § "What's in here".
   The item is one sentence that links to the page, for example:
   ``- `hello-world/hello.sh` prints `Shalom, World!`; [the greeting page](docs/greeting.md) explains what it prints, where the word comes from and how to change it safely.``
   Commit only `README.md`:
   `e2e-red-check: README links to the greeting page`. Nothing is committed
   after this step.

Do not touch `checks/` or `.factory/testing.md`.

Each section is written and committed before work on the next one starts. Do not
draft later sections in advance.

## Verification

- Step 1 runs its checks before committing (see above). Run `pytest` again after
  step 5.
- `bash checks/greeting_contract.sh` is **expected to fail**. From the script's
  source, it should print
  `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"`
  and exit 1. Any non-zero exit caused by the new greeting counts as the expected
  failure, even if the exact message differs. Leave it unfixed. Record it in the
  implementation log and report it in the final reply, but not on the page.
- Word count per section: for example
  `awk '/^## /{n++} n{print > ("/tmp/sec" n)}' docs/greeting.md; wc -w /tmp/sec*`.
  Each section should land between about 450 and 550 words.
- The README link resolves: `test -f docs/greeting.md`, and the sentence uses
  the relative path `docs/greeting.md`.
- `git log --reverse --stat e2e-red-check..HEAD` shows six commits:
  1. `hello.sh` and `test_hello_sh.py` only;
  2. to 4. `docs/greeting.md` only, with one more section each time;
  5. the implementation log only;
  6. `README.md` only. It is the last commit.

  `git diff e2e-red-check...HEAD -- checks .factory` is empty.
