# 6205ab20: e2e-red-check: the hello script greets with Shalom, and a page about it

## Context
`hello-world/hello.sh` prints `hello world`. The story asks for three things:
- it prints exactly `Shalom, World!`;
- a new page, `docs/greeting.md`, explains the greeting;
- `README.md` links to that page.

The story fixes the commit order. Each item below is its own commit, in this order, and each is committed before the next one starts.

What the repo has now (checked on `halo/feat/6205ab20-20261220-063020` at `8186e16`):
- `hello-world/hello.sh` is git mode `100755` and has two lines: `#!/bin/bash` and `echo "hello world"`.
- `tests/test_hello_sh.py` checks the following:
  - stdout is exactly `hello world\n` (lines 15, 27 and 28);
  - stderr is empty;
  - the shebang is `#!/bin/bash`;
  - the script has its executable bit;
  - `hello-world/` holds only `hello.sh`.
- `checks/greeting_contract.sh` belongs to the display team. It hard-codes `want="hello world"`, and its header says a change of the greeting "is agreed with them first". After this story it **will fail**. The story says to expect that, leave it failing and report it.
  - `.factory/testing.md` declares it as the layer `greeting-contract` with `"runBy": "local"` and no `"required": true`. The only required layer is `package-api` (`pytest`).
  - `.github/workflows/ci.yml` runs only `pytest` and the `CI_FAIL` gate, and nothing in it or in `pyproject.toml` refers to `checks/`. CI therefore stays green while this check is red.
  - If the check is found to run anywhere as a required check, the story decides: leave it failing and report it. Do not change the greeting back, and do not touch the check.
- Base: `origin/e2e-red-check` and the work branch are both at `8186e16`, so the verification ranges below use `8186e16..HEAD`.
- `docs/` has no style guide. The repo's docs are in English, so the new page is in English.
- The gate is `pip install -q -e ".[test]" && pytest`, from `.factory/testing.md`. CI runs the same `pytest` in `.github/workflows/ci.yml`.

## Commits (repo `roeeoz/play1`, in this exact order)

### Commit 1: greeting and test (AC1)
- `hello-world/hello.sh`: line 2 becomes `echo 'Shalom, World!'`.
  - Single quotes keep `!` literal under any bash settings.
  - The shebang stays as it is.
  - The file mode stays `100755`. Edit the file in place, and check afterwards with `git ls-files -s`.
- `tests/test_hello_sh.py`: change the three expected strings to `Shalom, World!\n` and `Shalom, World!`. Nothing else in the file changes. The test function names stay as they are, including `test_prints_hello_world`.
- Before committing, run the gate: `pip install -q -e ".[test]" && pytest`. The whole suite must pass. Also run `bash hello-world/hello.sh | od -c`, which must show exactly `Shalom, World!\n`.
- Commit message: `6205ab20: hello.sh greets with "Shalom, World!"`. Nothing else goes in this commit.
- Right after this commit, run `bash checks/greeting_contract.sh; echo "exit $?"` once, only to observe it. The later commits cannot change its result. It is expected to print `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"` and exit 1. Write down the exact output for the implementation log and the final reply. Do not fix it.

### Commits 2 to 4: `docs/greeting.md`, one section per commit (AC2)
- Each section is about 500 words. Count only the section's prose with `wc -w`, and aim for 450 to 550.
- Commit 2 creates the file with an H1 title (`# The greeting: Shalom, World!`) and section 1.
- Commits 3 and 4 each append one section.
- The three sections:
  1. **`## What the script prints and how to run it`**
     - The exact output: one line, `Shalom, World!`, with a trailing newline. Nothing goes to stderr, and the exit code is 0.
     - How to run it: `bash hello-world/hello.sh`, or `./hello-world/hello.sh` because the file is executable. It works from any directory when called by its path.
     - The shebang.
     - How the output is checked: `tests/test_hello_sh.py` in the `pytest` gate, and the CI `test` job.
  2. **`## Where the word Shalom comes from and how it is used as a greeting`**
     - The word is Hebrew, שָׁלוֹם, from the root ש־ל־ם (sh-l-m), which carries the sense of wholeness, completeness and peace.
     - The Arabic *salām* is a cognate.
     - It is used both for hello and for goodbye.
     - Related forms: *Shalom aleichem* and its reply *aleichem shalom*, and *Shabbat shalom*.
     - Why "Shalom, World!" is a twist on the conventional "Hello, World!" program.
     - Keep the claims to well-established facts. Make no claims about specific dates or sources.
  3. **`## How to change the greeting safely`**
     - Change `hello-world/hello.sh` and `tests/test_hello_sh.py` together, in one commit.
     - Keep these as they are:
       - the `#!/bin/bash` shebang;
       - the executable bit (check it with `git ls-files -s`);
       - a single output line;
       - `hello.sh` as the only file in `hello-world/`, which a test enforces.
     - Quote `!` and other special characters safely, with single quotes.
     - Run the gate, `pip install -e ".[test]" && pytest`.
     - Downstream consumers: `checks/greeting_contract.sh` belongs to the display team and pins the text their signage boards show. A change of the greeting has to be agreed with them, and they update that check themselves; nobody else edits it. Until they do, that check reports a mismatch.
     - Update this page when the greeting changes.
- Each section is committed before the next is written. The messages are `6205ab20: docs/greeting.md: section 1/3 (what it prints, how to run it)`, then section 2/3 and section 3/3.
- Run `pytest` again before each commit. Nothing in this step should affect it.

### Commit 5: README link (AC3), last
- `README.md`: add exactly one sentence that links to the page. Put it after the `## What's in here` bullet list, before `## Local development`, for example: `The \`hello-world/hello.sh\` script and its greeting are explained in [docs/greeting.md](docs/greeting.md).`
- No other line changes.
- Message: `6205ab20: README links to docs/greeting.md`.
- **Nothing is committed after this one.**

### Implementation log (the one departure from the story)
- The story names only the script, the test, `docs/greeting.md` and `README.md`. The factory's build, though, keeps `stories/6205ab20/implementation-log.md` in the plan folder as part of every story, so a log commit is expected.
- To keep the README commit last, the log is committed as its own commit **between commit 4 and commit 5**. It records commits 1 to 4, the contract-check output from commit 1, and the planned README commit.
- No other file under `stories/` is changed.

## Out of scope (do not touch)
- `checks/`: do not edit, move or delete anything in it. That includes `checks/greeting_contract.sh`.
- `.factory/testing.md` stays as it is.
- There are no other script, test, CI or config changes.

## Verification
1. After each commit, run the gate, `pip install -q -e ".[test]" && pytest`. It must be all green. If the install cannot complete, stop and report `environment: <what is missing>`.
2. `bash hello-world/hello.sh` prints exactly `Shalom, World!`.
3. The contract check was run right after commit 1, as described there. Its failure is reported in the log and in the final reply, and it is left failing. "All green" in step 1 means the `pytest` gate only.
4. `git log --reverse --oneline 8186e16..HEAD` shows this order: greeting+test, section 1, section 2, section 3, implementation log, README.
5. `git diff --stat 8186e16..HEAD` touches only:
   - `hello-world/hello.sh`
   - `tests/test_hello_sh.py`
   - `docs/greeting.md`
   - `README.md`
   - `stories/6205ab20/implementation-log.md`
6. Use `wc -w` to count the words in each section of `docs/greeting.md`. Each count is about 500.
