# Implementation log — Q7BS2-4: add a web shout helper

## What changed
- `web/shout.js` (new, CommonJS like the rest of `web/`): `shout(text)` returns
  `text.toUpperCase() + '!'`, exported as `module.exports = { shout }`
  (use: `const { shout } = require('./shout')`).
- `web/shout.test.js` (new, `node:test`, same style as `web/ok.test.js`): asserts
  `shout('hello') === 'HELLO!'`.

Built as the plan says, with no departures. No `package.json` change and no new dependencies.

## Verification
- `cd web && node --test shout.test.js` → 1 pass, 0 fail.
- `cd web && npm test` → `shout upper-cases the text and appends !` and `passes` pass.
  One test fails: `pre-existing failure` in `web/broken.test.js`.
- The same `npm test` on the base (my changes stashed) shows the same `pre-existing failure`,
  so it was failing before this story. It fails on purpose on the target branch
  (`qa-20261207b-s2-base`), is out of scope, and is left untouched.
- `git diff --stat origin/qa-20261207b-s2-base...HEAD -- . ':!stories/Q7BS2-4'` →
  only `web/shout.js` and `web/shout.test.js`.

## Scope note
Outside `web/`, the branch carries only this story's plan folder (`stories/Q7BS2-4/`:
the plan and this log), which the platform writes as the story's record.

## Not handled
- The story doesn't define non-string input, so it isn't handled: calling `shout` with a non-string throws, as plain JS would.
