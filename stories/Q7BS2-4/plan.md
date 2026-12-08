# Plan — Q7BS2-4: add a web shout helper

## Context
Story Q7BS2-4 (QA-20261207B-AW1): web pages need a helper to emphasise a message.
Add `web/shout.js` exporting `shout(text)` → upper-cased text with `!` appended
(`shout("hello")` → `"HELLO!"`), plus a `node --test` test in `web/`. Only `web/` may change.

Repo: `roeeoz/play1`, work branch `halo/feat/q7bs2-4-20261208-004221`, target `qa-20261207b-s2-base`.

## Findings from exploration
- `web/package.json`: `"test": "node --test"`, no `"type"` field → files are **CommonJS**.
  Node v22 in the environment.
- Existing tests `web/ok.test.js` and `web/broken.test.js` use
  `const test = require('node:test'); const assert = require('node:assert');`.
  `web/` has no source modules yet, and nothing in the repo references `shout`, so no
  existing consumer constrains the export shape.
- `web/broken.test.js` fails on purpose on the target branch: it holds `assert.equal(1, 2)`
  with the comment "QA-20261207B-S2 pre-existing failure", and the base commit `200c6ef`
  is titled "base for the check round's suite discovery (web/ suite with a pre-existing
  failure, silent CI)". `npm test` in `web/` is red before and after this story.
- No `.factory/memory/`, no AGENTS.md/CLAUDE.md at repo root.

## Changes (only in `web/`)
1. **`web/shout.js`** (new, CommonJS, matches the existing style):
   ```js
   function shout(text) {
     return text.toUpperCase() + '!';
   }
   module.exports = { shout };
   ```
   - Exactly the story's behaviour. Non-string input isn't defined by the story, so the
     helper doesn't add any: it is not coerced, and calling with a non-string throws as
     plain JS would.
   - Export: named, `module.exports = { shout }`, used as
     `const { shout } = require('./shout');`. The story only says "exporting `shout(text)`".
     The named form satisfies that wording, keeps room for more helpers in the module,
     and has no existing consumer to break (the file is new).
2. **`web/shout.test.js`** (new; `node --test` picks it up through the `*.test.js` name),
   same style as `ok.test.js`: one test asserting the story's example,
   `shout('hello')` → `'HELLO!'`.

No change to `package.json`, no new dependencies.

## Scope notes
- **Story documents vs. "Nothing outside `web/` changes".** The code change is confined to
  `web/`. The branch will also carry this story's plan folder `stories/Q7BS2-4/`
  (`plan.md` and `implementation-log.md`). The factory platform writes these on every
  story branch as the story's record, and the build doesn't author them as part of the
  change. That is a departure from the literal criterion, and the merge request's
  reviewer should read it as the platform's record, not a code change. The build commits
  nothing else outside `web/`.
- **Not** fixing or removing `web/broken.test.js`: its failure is intentional on the target
  branch (see findings) and not part of this story. Expect `npm test` to show exactly one
  failure, `pre-existing failure`, the same as the base.

## Verification
- `cd web && node --test shout.test.js` → passes.
- `cd web && npm test` → the shout test and `passes` pass; the only failure is the
  pre-existing `pre-existing failure` in `broken.test.js` (same as base).
- `git diff --stat qa-20261207b-s2-base...HEAD -- . ':!stories/Q7BS2-4'` shows only
  `web/shout.js` and `web/shout.test.js`.
