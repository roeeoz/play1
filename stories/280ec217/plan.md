# Plan — QA-20261230-S8: `initials` helper (test only, do not merge)

## Context
A QA test story: add a pure helper and its unit tests to `harel-pdlc-frontend`, used nowhere. Its merge request is closed without merging. No Jira ticket, epic, attachment or web link is involved: the story text is the whole ticket.

## The change, per repository

### `harel-pdlc-frontend-539650d6a7` (MR into `develop`)
- **Create `src/lib/initials.ts`** — one exported pure function, styled like `src/lib/listPhrase.ts` (a leading comment, no imports):
  ```ts
  // initials is the first letter of each word of a name, upper-cased:
  // 'ada lovelace' → 'AL'; '' for an empty or blank name.
  export function initials(name: string): string {
    return name.split(/\s+/).filter(Boolean).map((w) => w.charAt(0).toUpperCase()).join('');
  }
  ```
- **Create `tests/unit/initials.test.ts`** — Node's test runner, as `tests/unit/listPhrase.test.ts` does (`node:assert/strict`, `node:test`, import from `../../src/lib/initials.ts`). Cases:
  - `'ada lovelace'` → `'AL'` (the story's example)
  - one word `'ada'` → `'A'`; three words `'ada king lovelace'` → `'AKL'`
  - already upper or mixed case `'Ada LOVELACE'` → `'AL'`
  - extra whitespace (leading, trailing, runs of spaces, tabs) `'  ada \t lovelace  '` → `'AL'`
  - empty `''` and blank `'   '` → `''`
  - hyphenated `'jean-luc picard'` → `'JP'` (pins the word rule below)

### `play1-79db628f23` (MR into `qa-20261230/s7-base`)
- No code change. It only carries the plan and build log Halo commits.
- Note: the base `qa-20261230/s7-base` is not on the remote yet (`s4`–`s6-base` are) and is named S7 for story S8. It is Halo's setting, not the plan's; confirm it before the build opens the MR.

## Decisions
- **Words** are runs of non-whitespace (split on `/\s+/`, empty pieces dropped, so no `trim` is needed). The story leaves this open; whitespace is the plain reading of "word". Hyphens and punctuation do not split words (`'jean-luc picard'` → `'JP'`).
- **First letter** is the first UTF-16 code unit of each word (`charAt(0)`, which needs no non-null assertion), upper-cased with `toUpperCase()`. A name starting with an emoji or another character outside the Basic Multilingual Plane gives a lone surrogate; accepted, as the story names only plain names. No locale handling or digit/punctuation filtering: the story asks for none.
- No doc change: `AGENTS.md` maps no doc to a new `src/lib/` helper outside its table, and nothing uses it.

## Tests
`tests/unit/initials.test.ts` proves it. In the session: `npm run test:unit` and `npm run lint` (per `.factory/testing.md`); no component spec, as no screen changes.

## Departures and what is left out
- **An `initials` already exists** in `src/lib/auth.ts:704` (avatar initials: first and last word only, two letters of a single word, with a fallback; used by `HaloSidebar.tsx`). Its rule differs from the story's (every word, one letter each), so the plan adds the new file as asked and does not reuse, merge with or touch the existing one — the repository's "reuse over duplicating" rule is set aside only because the story explicitly asks for a separate, unused function in a test-only MR.
- Not wired into any component, not exported from an index, no docs: the story says "change nothing else and use it nowhere".
