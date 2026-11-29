# Feature Specification Document — Hello world bash script in a dedicated folder (FINS-1)

> Status: in-progress intake draft (NOT_READY). Two blocking questions are open; see §8.

## 1. Feature Overview

- **What is built:** a minimal hello-world bash script, `hello.sh`, in its own dedicated folder `hello-world`, that prints exactly `hello world` when run.
- **Problem:** developers in this repository want a verified, runnable starting point for shell scripting that does not clutter existing directories.
- **Target users:** developers working in this repository (per product memory, internal developers who often run the project's scripts inside shell substitutions such as `$(qa/script.sh)`, so any extra output breaks their commands).
- This is the only story of its epic.

## 2. Goals & Non-Goals

### Story context

This is the only story of the epic. The script lives in a new folder named `hello-world` with no other files in it. The script is named `hello.sh`, includes a shebang line (`#!/bin/bash`), has executable permissions, and prints exactly "hello world" to standard output when run. Out of scope: additional scripts, CI/CD integration, documentation files.

### Goals

- A new folder `hello-world` containing exactly one file, `hello.sh`.
- `hello.sh` starts with `#!/bin/bash`, is executable, and runs directly (`./hello-world/hello.sh`) without `bash` in front of it.
- Running it prints exactly `hello world` on standard output and exits with code 0.

### Non-Goals

- Additional scripts.
- CI/CD integration (no change to `.github/workflows/ci.yml`).
- Documentation files (README, docs inside the folder, etc.) — but see open question Q2 on the repository's mandatory `CHANGELOG.md` line.
- Any change to the existing Python `hello_world()` helper (`src/testbed_utils/hello.py`, which returns `Hello, world!`); it is unrelated and stays as is.

## 3. Functional Requirements

- **FR1 — Location.** The script is `hello-world/hello.sh`; the folder holds no other file. *(Where `hello-world` sits — repository root as the story says, or under `qa/` as the standing script rule says — is open question Q1.)*
- **FR2 — Direct execution.** The first line is `#!/bin/bash`; the file has executable permission and runs without an explicit `bash`.
- **FR3 — Output.** With no arguments, the script writes exactly `hello world` (lowercase, no leading or trailing whitespace, no additional lines) to standard output, nothing to standard error, and exits with code 0.
- **FR4 — Arguments (pending Q1).** The story says nothing about arguments. If the standing script rule applies, `--help` prints exactly one summary line on stdout with exit 0, and any other argument prints a short one-line error on stderr, nothing on stdout, exit 2. If it does not apply, argument behaviour stays unspecified.
- **Edge cases:** run from any working directory gives the same output; output is safe to use inside `$(...)`.

## 4. User Experience & Behavior

- **Flow:** the developer runs `./hello-world/hello.sh` from the repository root and sees `hello world`; `echo "$(./hello-world/hello.sh)"` yields exactly `hello world`.
- **Output format:** a single line `hello world`. The story's criterion "no leading or trailing whitespace and no additional lines" is read as: the captured output (as `$(...)` captures it) equals `hello world`; the single terminating newline that `echo` writes is allowed (see Assumptions).
- No look-and-feel, colours or interaction beyond the terminal line. The brand rule (teal primary actions) does not apply to a CLI script.

## 5. Acceptance Criteria

1. Scenario 1 — Happy path: script execution. Given the repository contains a folder named `hello-world` with a file named `hello.sh`, When a developer executes `./hello-world/hello.sh`, Then the script prints exactly "hello world" to standard output and exits with code 0.
2. Scenario 2 — Happy path: folder isolation. Given the `hello-world` folder exists in the repository, When a developer lists its contents, Then the only file present is `hello.sh`.
3. Scenario 3 — Happy path: direct execution via shebang. Given `hello.sh` has a shebang line `#!/bin/bash` and executable permissions set, When a developer runs the script without explicitly invoking bash, Then it executes successfully without requiring `bash hello.sh`.
4. Scenario 4 — Edge case: output exactness. Given the script is executed, When the output is captured, Then it contains exactly the lowercase string "hello world" with no leading or trailing whitespace and no additional lines.

## 6. Dependencies & Constraints (product-level)

- **Standing script rule (product memory):** every script the project ships lives under `qa/`, prints only to stdout on success, answers `--help` with one summary line (exit 0) and refuses other arguments (one-line stderr error, exit 2). The story's `hello-world` folder at the root collides with "lives under `qa/`" — Q1.
- **Repository gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`):** rule 2 (a new shell script is executable and starts with a shebang) matches the story. Rule 4 requires every pull request to add a line under `## Unreleased` in `CHANGELOG.md` (created if missing; absent on the base branch today), otherwise a blocker `PLAY-G4`. The story lists "documentation files" as out of scope — Q2.
- **Test gate (`.factory/testing.md`, `.github/workflows/ci.yml`):** `pip install -e ".[test]"` + `pytest`; the story does not change CI.
- Base branch is `bench/two-lines/smoke`; neither `hello-world/` nor `qa/` exists there (`main` has unrelated copies, which are not a base).

## 7. Technical Design (deferred to STRUCTURE)

How the script is verified (e.g. a pytest that runs it, given the test gate is pytest) and its exact body are for STRUCTURE.

## 8. Open Questions

- **Q1 (P0):** Where does the folder go, and does the standing script rule (`--help` one-liner, exit 2 on unknown arguments) apply? (a) `hello-world/hello.sh` at the repository root exactly as the story says, no argument handling; (b) `qa/hello-world/hello.sh` with the standing `--help`/unknown-argument behaviour, adjusting the path in criterion 1. Recommendation: (b), because the product owner set the rule for all future stories; pick (a) if this sandbox script is meant to be exempt from it.
- **Q2 (P0):** The repository gate blocks any pull request that does not add a line under `## Unreleased` in `CHANGELOG.md`, but the story puts "documentation files" out of scope. (a) Allow the one `CHANGELOG.md` line (the file is created at the root, outside `hello-world`, so the folder-isolation criterion still holds); (b) change the gate rule in the repository first, in a separate change. Recommendation: (a) — the out-of-scope line reads as docs for the script, and (a) is the only option that lets this story pass the gate as is.

## 9. Assumptions

- Output "exactly hello world" allows the single trailing newline of a normal terminal line; captured with `$(...)` it equals `hello world`. (Conservative: standard shell behaviour.)
- Running with no arguments writes nothing to stderr.
- The existing Python `hello_world()` helper is left untouched.
