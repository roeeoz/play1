# PLAY3-19 — QA-20261203-S1 upper-case script

## Context

Story PLAY3-19 asks for `qa/qa-20261203-s1.sh`, a bash script that prints its
first argument upper-cased, or prints `USAGE: qa-20261203-s1.sh <text>` and
exits 2 when there is no argument. Scope: that one file, plus a test if the
repository has a convention for one.

The repository has such a convention: shell scripts under `qa/` are covered by
pytest modules in `tests/` (e.g. `tests/test_qa_20261109_s1_a.py`,
`tests/test_qa_s3_greeting.py`), which run the script with `subprocess.run`
and assert exact stdout, stderr and exit code, plus the script's shape
(shebang, executable bit, LF endings). `.factory/testing.md` names `pytest` as
the only gate (the `test` job in `.github/workflows/ci.yml`). So the change is
**two new files**, nothing else modified.

## Files

1. `qa/qa-20261203-s1.sh` (new, mode 100755)
2. `tests/test_qa_20261203_s1.py` (new)

No other file changes (no README, no CI, no pyproject edits).

## 1. The script — `qa/qa-20261203-s1.sh`

Modelled on `qa/s2-hello.sh` (the existing bash script with argument handling):

```bash
#!/usr/bin/env bash
set -euo pipefail
# PLAY3-19: prints its first argument upper-cased; with no argument prints the usage line and exits 2.
# Usage: qa/qa-20261203-s1.sh <text>   (QA-20261203-S1)
if (($# == 0)); then
	printf '%s\n' 'USAGE: qa-20261203-s1.sh <text>'
	exit 2
fi
printf '%s\n' "$1" | tr '[:lower:]' '[:upper:]'
```

- Commit it executable (`git add --chmod=+x` or `chmod +x` before adding) — the
  tests run it directly, as the other qa tests do.
- LF line endings, tab indentation as in `qa/s2-hello.sh`.

### Decisions and assumptions (for the MR reviewer)

- **Usage line goes to stdout**, the same stream as the upper-cased output,
  because the story says "prints" for both and names no stream. Text is exactly
  `USAGE: qa-20261203-s1.sh <text>` followed by a newline; stderr stays empty.
- **"No argument" means `$# == 0`.** An explicitly empty argument (`""`) is an
  argument: it prints an empty line and exits 0. Arguments after the first are
  ignored.
- **Upper-casing uses `tr '[:lower:]' '[:upper:]'`**, not bash's `${1^^}`,
  because `${1^^}` needs bash 4+ and `/bin/bash` on macOS is 3.2, which
  `#!/usr/bin/env bash` picks up there unless a newer bash is first on PATH;
  `tr` works with both. Output is the argument plus one trailing newline.
  ASCII letters are always upper-cased; non-ASCII letters (e.g. `é`) depend on
  the platform's `tr` and locale and may pass through unchanged (GNU `tr` on
  the Ubuntu CI runner does not handle multibyte characters). See "Departures".
- `printf '%s\n'` (not `echo`) so arguments such as `-n` or containing `\` are
  printed literally.

## 2. The test — `tests/test_qa_20261203_s1.py`

Same structure as `tests/test_qa_20261109_s1_a.py` (`REPO_ROOT`, `SCRIPT`,
a `run_script(args, cwd=None)` helper using `subprocess.run([...], capture_output=True, text=True, timeout=10)`),
with test classes:

- `TestUpperCase`
  - `"hello"` → rc 0, stdout `"HELLO\n"`, stderr `""`
  - mixed text with spaces/digits/punctuation, e.g. `"Hello, World 42!"` → `"HELLO, WORLD 42!\n"`
  - already upper-case `"ABC"` → `"ABC\n"`
  - only the first argument is used: `["abc", "def"]` → `"ABC\n"`
  - literal handling: `["-n"]` → `"-N\n"`; `["a\\tb"]` (backslash kept) → `"A\\TB\n"`
  - empty argument `[""]` → rc 0, stdout `"\n"`
  - runs from another directory (`cwd=tmp_path`) with the same output, as
    `TestRunFromAnotherDirectory` does in `tests/test_qa_20261109_s1_a.py`
- `TestNoArgument`
  - `[]` → rc 2, stdout `"USAGE: qa-20261203-s1.sh <text>\n"`, stderr `""`
- `TestScriptShape` (the same shape checks `tests/test_qa_20261109_s1_a.py`
  makes for its script — shebang, executable bit, LF endings; the executable
  bit matters because the tests run the script directly)
  - starts with `b"#!/usr/bin/env bash\n"`
  - owner-executable bit set
  - no `\r` in the file

## Verification

From the repo root (`play1-79db628f23`):

1. `pip install -q -e ".[test]" && pytest` — the whole suite passes, including
   the new module (`pytest tests/test_qa_20261203_s1.py` for a focused run).
2. Manual: `qa/qa-20261203-s1.sh 'hello world'` → `HELLO WORLD`;
   `qa/qa-20261203-s1.sh; echo $?` → usage line on stdout, `2`.
3. `git diff --stat main...HEAD` shows only the two new files, and
   `git ls-files -s qa/qa-20261203-s1.sh` shows mode `100755`.
4. If `shellcheck` is available locally, run it on the script (not a repo gate;
   informational only).

## Departures from the story and choices it leaves open

- Adds the test file `tests/test_qa_20261203_s1.py`, which the story allows
  ("plus a test for it if the repository has a convention for one"). The
  convention was checked in the checkout: `tests/test_qa_20261109_s1_a.py`,
  `tests/test_qa_s3_greeting.py` and `tests/test_hello_sh.py` each test a
  shell script with pytest, and `.factory/testing.md` names `pytest` as the
  repo's only gate.
- **Upper-casing is guaranteed for ASCII letters only.** The story does not
  limit it; non-ASCII letters may come out unchanged depending on platform and
  locale (see decisions). Tests cover ASCII only.
- **An empty argument (`""`) counts as an argument**: it prints an empty line
  and exits 0. The story says only "when there is no argument"; this plan reads
  that as zero arguments (`$# == 0`), and the test pins it.
