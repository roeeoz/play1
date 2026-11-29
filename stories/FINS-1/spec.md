# Feature Specification Document — Hello world bash script in a dedicated folder (FINS-1)

> Status: READY_FOR_SPEC. The two intake questions were settled by the product owner's instruction to take the simplest reading consistent with what they already set; see §9.

## 1. Feature Overview

- **What is built:** a minimal hello-world bash script, `hello.sh`, in its own dedicated folder `qa/hello-world`, that prints exactly `hello world` when run.
- **Problem:** developers in this repository want a verified, runnable starting point for shell scripting that does not clutter existing directories.
- **Target users:** developers working in this repository (per product memory, internal developers who often run the project's scripts inside shell substitutions such as `$(qa/script.sh)`, so any extra output breaks their commands).
- This is the only story of its epic.

## 2. Goals & Non-Goals

### Story context

This is the only story of the epic. The script lives in a new folder named `hello-world`, placed under `qa/` as the standing script rule requires (`qa/hello-world`), with no other files in it. The script is named `hello.sh`, includes a shebang line (`#!/bin/bash`), has executable permissions, prints exactly "hello world" to standard output when run, and follows the standing script rule for `--help` and unknown arguments. Out of scope: additional scripts, CI/CD integration, documentation files (the one `CHANGELOG.md` line the repository gate requires on every pull request is allowed, outside the folder).

### Goals

- A new folder `qa/hello-world` containing exactly one file, `hello.sh`.
- `hello.sh` starts with `#!/bin/bash`, is executable, and runs directly (`./qa/hello-world/hello.sh`) without `bash` in front of it.
- Running it with no arguments prints exactly `hello world` on standard output and exits with code 0.
- It answers `--help` and refuses unknown arguments as the standing script rule says.

### Non-Goals

- Additional scripts.
- CI/CD integration (no change to `.github/workflows/ci.yml`).
- Documentation files (README, docs inside the folder, etc.). The single line under `## Unreleased` in the root `CHANGELOG.md`, which the repository gate requires of every pull request, is not counted as one.
- Any change to the existing Python `hello_world()` helper (`src/testbed_utils/hello.py`, which returns `Hello, world!`); it is unrelated and stays as is.

## 3. Functional Requirements

- **FR1 — Location.** The script is `qa/hello-world/hello.sh`; the `hello-world` folder holds no other file. No `hello-world` folder is created at the repository root.
- **FR2 — Direct execution.** The first line is `#!/bin/bash`; the file has executable permission and runs without an explicit `bash`.
- **FR3 — Output.** With no arguments, the script writes exactly `hello world` (lowercase, no leading or trailing whitespace, no additional lines) to standard output, nothing to standard error, and exits with code 0.
- **FR4 — `--help`.** `--help` prints exactly one summary line on stdout (wording is STRUCTURE's choice; it says the script prints "hello world") and exits 0, nothing on stderr.
- **FR5 — Unknown arguments.** Any other argument prints a short one-line error on stderr, nothing on stdout, and exits 2.
- **FR6 — Changelog.** The pull request adds one line under `## Unreleased` in the root `CHANGELOG.md` (creating the file if missing), as the repository gate requires.
- **Edge cases:** run from any working directory gives the same output; output is safe to use inside `$(...)`.

## 4. User Experience & Behavior

- **Flow:** the developer runs `./qa/hello-world/hello.sh` from the repository root and sees `hello world`; `echo "$(./qa/hello-world/hello.sh)"` yields exactly `hello world`.
- `./qa/hello-world/hello.sh --help` shows one summary line; `./qa/hello-world/hello.sh --bogus` shows a one-line error on stderr and exits 2.
- **Output format:** a single line `hello world`. The story's criterion "no leading or trailing whitespace and no additional lines" is read as: the captured output (as `$(...)` captures it) equals `hello world`; the single terminating newline that `echo` writes is allowed (see Assumptions).
- No look-and-feel, colours or interaction beyond the terminal line. The brand rule (teal primary actions) does not apply to a CLI script.

## 5. Acceptance Criteria

1. Scenario 1 — Happy path: script execution. Given the repository contains a folder named `hello-world` (under `qa/`) with a file named `hello.sh`, When a developer executes `./qa/hello-world/hello.sh`, Then the script prints exactly "hello world" to standard output and exits with code 0.
2. Scenario 2 — Happy path: folder isolation. Given the `hello-world` folder exists in the repository, When a developer lists its contents, Then the only file present is `hello.sh`.
3. Scenario 3 — Happy path: direct execution via shebang. Given `hello.sh` has a shebang line `#!/bin/bash` and executable permissions set, When a developer runs the script without explicitly invoking bash, Then it executes successfully without requiring `bash hello.sh`.
4. Scenario 4 — Edge case: output exactness. Given the script is executed, When the output is captured, Then it contains exactly the lowercase string "hello world" with no leading or trailing whitespace and no additional lines.
5. Running `./qa/hello-world/hello.sh --help` prints exactly one summary line on standard output, nothing on standard error, and exits with code 0.
6. Running `./qa/hello-world/hello.sh` with any other argument prints a short one-line error on standard error, nothing on standard output, and exits with code 2.
7. The pull request adds one line under "## Unreleased" in the root `CHANGELOG.md`, and no other documentation file.

## 6. Dependencies & Constraints (product-level)

- **Standing script rule (product memory):** every script the project ships lives under `qa/`, prints only to stdout on success, answers `--help` with one summary line (exit 0) and refuses other arguments (one-line stderr error, exit 2). The folder is therefore `qa/hello-world`, and FR4–FR5 apply.
- **Repository gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`):** rule 2 (a new shell script is executable and starts with a shebang) matches the story. Rule 4 requires every pull request to add a line under `## Unreleased` in `CHANGELOG.md` (created if missing; absent on the base branch today), otherwise a blocker `PLAY-G4`. That one line is in scope (FR6); it is not a "documentation file" in the story's sense.
- **Test gate (`.factory/testing.md`, `.github/workflows/ci.yml`):** `pip install -e ".[test]"` + `pytest`; the story does not change CI.
- Base branch is `bench/two-lines/smoke`; neither `hello-world/` nor `qa/` exists there (`main` has unrelated copies, which are not a base).

## 7. Technical Design (deferred to STRUCTURE)

How the script is verified (e.g. a pytest that runs it, given the test gate is pytest) and its exact body are for STRUCTURE.

## 8. Open Questions

- None blocking. The exact `--help` and error wording is left to STRUCTURE.

## 9. Assumptions

- **Q1 — folder location and standing rule (resolved in auto mode):** the folder is `qa/hello-world/hello.sh` and the standing script rule (`--help`, exit 2 on unknown arguments) applies, because the product owner set that rule for all future stories. Criterion 1's path was changed to `./qa/hello-world/hello.sh`; criteria 5–6 were added. Risk: if the owner wanted a root-level folder exempt from the rule, the path and argument handling change.
- **Q2 — CHANGELOG line (resolved in auto mode):** the one `CHANGELOG.md` line under `## Unreleased` the repository gate requires is allowed at the repository root; "documentation files" is read as docs for the script. Criterion 7 was added.

- Output "exactly hello world" allows the single trailing newline of a normal terminal line; captured with `$(...)` it equals `hello world`. (Conservative: standard shell behaviour.)
- Running with no arguments writes nothing to stderr.
- The existing Python `hello_world()` helper is left untouched.
