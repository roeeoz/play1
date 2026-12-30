## Summary

- QA test story, not to be merged: adds a pure `initials(name)` helper to `harel-pdlc-frontend` (`src/lib/initials.ts`) — the first letter of each whitespace-separated word, upper-cased, at most three letters (`'ada lovelace'` → `'AL'`, `'augusta ada king lovelace'` → `'AAK'`; `''` for an empty or blank name).
- Unit tests in `tests/unit/initials.test.ts`. Nothing else changes and nothing uses the helper.
- `play1` carries only the plan and this log.

## Build

### What changed
- `harel-pdlc-frontend`: new `src/lib/initials.ts` and `tests/unit/initials.test.ts`, as the plan gives them (one commit).
- `play1`: this log only.

### What ran
- `node --test tests/unit/initials.test.ts`: 3 tests, all pass (one-word, multi-word, mixed case, extra whitespace and tabs, hyphenated name, empty and blank).
- `npm run test:unit`: 938 pass, 0 fail.
- `npm run lint` (`tsc` over both projects): passes.

### Not verified
- No screen changes, so no component spec and no screenshot; `contract:verify` not run, as no API contract is touched.

### Departures from the plan
- None. As the plan notes, `src/lib/auth.ts` already has a different avatar `initials`; it is left untouched, as the story asks for a separate, unused function.

## Review fix: at most three letters

- Review thread on MR 780 (roeeoz): return at most three letters and test a four-word name.
- `harel-pdlc-frontend`: `initials` now keeps the first three words only (`.slice(0, 3)`); new test: `'augusta ada king lovelace'` → `'AAK'`, and an eight-word name → `'ABC'`.
- Departure from the story and the plan: the story says "each word"; the reviewer's cap of three letters now overrides that. "At most three" is read as the first three words' letters.
- Ran: `node --test tests/unit/initials.test.ts` (4 tests pass), `npm run lint` (passes).

## Review question: hyphenated names

- MR 780 comment (roeeoz) asked whether `jean-luc` counts as one word and whether a test covers it.
- Answer: yes. Words are split on whitespace only, so `'jean-luc picard'` gives `'JP'`. This is already tested in `tests/unit/initials.test.ts:19`, as the plan decided. No code change.
- Ran: `node --test tests/unit/initials.test.ts` (4 tests pass).
