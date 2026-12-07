# Plan — Q7BS2-1: add a web greeting helper

## Context
Story Q7BS2-1 asks for a small greeting helper so web pages can greet a user by
name: `web/greet.js` exporting `greet(name)` → `Hello, <name>!`, with a
`node --test` test in `web/`. Only `web/` may change.

Current state of `web/` (repo `roeeoz/play1`, branch
`halo/feat/q7bs2-1-20261207-192959`, cut from `qa-20261207b-s2-base`). The planner read
these files and ran the suite:
- `web/package.json` holds exactly `name`, `version`, `private` and
  `"scripts": { "test": "node --test" }`. It has no `"type"` field, so `.js` files are
  **CommonJS**.
- `web/ok.test.js` is a passing test written in CommonJS:
  `const test = require('node:test'); const assert = require('node:assert');`.
- `web/broken.test.js` contains `assert.equal(1, 2)` under the comment
  `// QA-20261207B-S2 pre-existing failure: this test fails on purpose on the base branch.`
  The base branch's head commit says the same thing: "base for the check round's suite
  discovery (web/ suite with a pre-existing failure, silent CI)".
- Running `npm test` in `web/` today (Node v22.23.4) finds **both** `*.test.js` files
  through `node --test`'s default discovery. Result: `# tests 2`, `# pass 1`, `# fail 1`.
  So a new `web/greet.test.js` will be found with no change to `package.json`.
- The repo has no `CLAUDE.md` or `AGENTS.md`. `.factory/` holds only plugins. Its
  layout gate checks Python, shell scripts and file size, none of which this change
  touches.
- CI (`.github/workflows/ci.yml`) runs only pytest and a `CI_FAIL` marker check, and
  never runs the `web/` suite. Its `pull_request` trigger only fires for
  `qa-never-matches/**`, so CI does not run on this PR.

## Changes (only in `web/`)
1. **New `web/greet.js`** (CommonJS, matching the existing files):
   ```js
   'use strict';

   function greet(name) {
     return `Hello, ${name}!`;
   }

   module.exports = { greet };
   ```
2. **New `web/greet.test.js`**, written like `ok.test.js`: **one** `test(...)` that
   requires `./greet` and checks `assert.strictEqual(greet('Ada'), 'Hello, Ada!')`, the
   story's example. That single test also checks
   `assert.strictEqual(greet('Grace'), 'Hello, Grace!')`, a second name that shows the
   name is inserted and not hard-coded. It is one test case with two assertions.

No change to `web/package.json` and no code change outside `web/`.

## Decisions and assumptions (for the MR reviewer)
- **The pre-existing failing test is left alone.** `web/broken.test.js` fails on
  purpose on the base branch, as its comment and the base commit message both say, and
  it is not part of this story. The story asks that the new test is *run by* `npm test`,
  not that the whole suite passes. After this change `npm test` in `web/` still exits
  non-zero with exactly one failure, the pre-existing one, and the greet test passes.
  The build reports this plainly in the implementation log and the MR. It does not hide
  the failure and does not "fix" it.
- **No input validation.** The story specifies only the output format. `greet` does no
  trimming, type checking, defaulting or HTML-escaping, so `greet(undefined)` returns
  `Hello, undefined!`. Escaping is the caller's job. Adding it would change the return
  value the story specifies.
- **Departure from the story: the plan-folder records outside `web/`.** The acceptance
  criterion "Nothing outside `web/` changes" holds for every file the build writes as
  code: its commits touch only `web/greet.js` and `web/greet.test.js`. The factory still
  keeps the story's records on the work branch:
  - `stories/Q7BS2-1/plan.md`, which the platform writes before the build;
  - `stories/Q7BS2-1/implementation-log.md`, the log the build is required to keep.

  Earlier factory stories such as `stories/PLAY2-134/` were merged with their records
  the same way. The build cannot keep these files off the branch. It changes nothing
  else outside `web/` and leaves every existing file untouched. If the story owner wants
  the records off the merged branch, they can be dropped at merge time without touching
  the code.

## Verification
From `web/`:
- `npm test` should report `# tests 3`, `# pass 2`, `# fail 1`. The only failure should
  be `pre-existing failure` in `broken.test.js`, and the greet test should be `ok`.
- `node --test greet.test.js` should exit 0 with 1 test passing.
- `node -e "console.log(require('./greet').greet('Ada'))"` should print `Hello, Ada!`.

From the repo root, run the unfiltered diff:
`git diff --name-only qa-20261207b-s2-base...HEAD`. It should list exactly
`web/greet.js` and `web/greet.test.js`, plus the platform records under
`stories/Q7BS2-1/` (`plan.md`, `implementation-log.md`) and nothing else. Any other
path is a failure, and the build must remove that change before finishing.
