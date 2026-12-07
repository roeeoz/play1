# Implementation log — Q7BS2-1: add a web greeting helper

## What was done
- Added `web/greet.js` (CommonJS, like the other files in `web/`), which exports `greet(name)` and returns `` `Hello, ${name}!` ``.
- Added `web/greet.test.js`, a `node:test` test with two assertions: `greet('Ada')` → `Hello, Ada!` (the story's example), and `greet('Grace')` → `Hello, Grace!` (shows the name isn't hard-coded).
- `web/package.json` is unchanged, because `node --test` finds `*.test.js` on its own.

Commit: `Q7BS2-1: add web greet(name) helper with node:test test`. It touches only `web/greet.js` and `web/greet.test.js`.

## Departures from the plan
None in the code.

The plan's diff check expected `plan.md` and `implementation-log.md` under `stories/Q7BS2-1/`. The branch also has `stories/Q7BS2-1/approval.json`. The platform wrote that file in the "plan approved" commit (`11061dc`) before the build started, so it is a platform record like `plan.md`, not a build change.

## What was run (Node v22, from `web/`)
- `npm test`: `# tests 3`, `# pass 2`, `# fail 1`. The new test `greet returns "Hello, <name>!"` is `ok`. The one failure is `pre-existing failure` in `broken.test.js`, which fails on purpose on the base branch `qa-20261207b-s2-base`. This story doesn't cover it, so it was left alone. **Because of it, `npm test` still exits non-zero.**
- `node --test greet.test.js`: 1 test, 1 pass, exit 0.
- `node -e "console.log(require('./greet').greet('Ada'))"`: prints `Hello, Ada!`.
- `git diff --name-only origin/qa-20261207b-s2-base...HEAD` lists: `stories/Q7BS2-1/approval.json`, `stories/Q7BS2-1/plan.md`, `web/greet.js` and `web/greet.test.js`. The log will be added beside them. Outside `web/`, only the platform's story records differ.

## Notes for the reviewer
- `greet` doesn't validate, trim or HTML-escape its input. The story asks only for the output format, and escaping is the caller's job. `greet(undefined)` returns `Hello, undefined!`.
- The repo's CI doesn't run the `web/` suite. Its `pull_request` trigger doesn't match this branch either, so CI won't report on this MR.

## Check round 1: finding `TESTS-play1-79db628f23-web-npm-test` (`web: npm test` fails)
**Left open on purpose. Nothing changed in code.**

The platform says the failure is "not the same" as on the base. That is only because the output differs: the output now also includes the new passing test. In the platform's own output, the only failing test is `not ok 1 - pre-existing failure` at `web/broken.test.js:6` (`1 == 2`). That is the same test, assertion and location that fails on the base branch `qa-20261207b-s2-base`.

The new test `ok 2 - greet returns "Hello, <name>!"` passes. The diff doesn't touch `web/broken.test.js`, which fails on purpose: its own comment and the base commit message both say so.

Making `npm test` exit 0 would mean editing or deleting that test. That is outside the story, and the approved plan says to leave it alone. So the build doesn't do it. If the story owner wants the `web/` suite green, it needs its own decision: fix or remove `broken.test.js` on the base branch, or in a separate story.
