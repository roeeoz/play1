# HSEVEN-1 — README says play1 is a sandbox of the Halo factory

## Context

Story HSEVEN-1 (e2e-halo171): a visitor to play1 should learn from the README's
first paragraph that the repository is a sandbox the Halo factory writes to.
Today `README.md` opens with the heading `# Demerzel coding-phase testbed` and a
first paragraph (lines 3–6) describing the fixture content for deterministic
coding-phase testing; nothing mentions the Halo factory.

## Change (one file: `README.md`)

Append one sentence to the end of the first paragraph (the paragraph that
begins "Fixture content for **deterministic coding-phase testing of the
Demerzel agent**" and ends "realism without flakiness."), keeping it in the
same paragraph (no blank line before it, wrapped at ~80 columns like the
surrounding text):

> This repository is a sandbox that the Halo factory writes to.

Resulting paragraph:

```
Fixture content for **deterministic coding-phase testing of the Demerzel agent**
(per `pdlc-infra/docs/plans/coding-phase-testing-plan.md`, option O6). It gives
the agent real branch/PR/push targets, real GitHub Actions CI classification,
and a deterministic fix loop — realism without flakiness. This repository is a
sandbox that the Halo factory writes to.
```

Nothing else in the README changes (heading, other sections untouched).

## Decisions and assumptions

- **Add, don't rewrite.** The sentence goes at the end of the existing first
  paragraph rather than replacing or reordering it. That is the smallest change
  that meets "in one sentence in its first paragraph", and the easiest to undo.
- **"First paragraph"** means the first block of text under the `#` heading.
  The heading itself is not a paragraph.
- **Criterion 2 ("No other file changes") is met only under a narrower
  reading. This is a departure from the story as literally written.** The
  build changes no file but `README.md`. The work branch will also carry the
  story's plan folder, `stories/HSEVEN-1/` (`plan.md`, `implementation-log.md`
  and whatever records the platform adds). The platform writes that folder,
  not the build, and the build cannot keep it off the branch. Every earlier
  factory story in this repo merged its folder the same way. For example,
  `d2cb72a` (PLAY2-8) changed `qa/qa-20261130-s3-c.sh` plus
  `stories/PLAY2-8/{approval.json,implementation-log.md,plan.md,summary.md}`,
  and `815f553` (PLAY3-14) also carried `stories/PLAY3-14/*`. So criterion 2
  is read as "no other repository content changes". The merge request
  description says this plainly.
- No tests or other docs change: the README is the doc, and there is no
  behaviour to test.

## Verification

Proportional to a one-sentence docs edit:

- `git diff --stat main...HEAD` (no exclusions) lists `README.md` and,
  besides it, only files under `stories/HSEVEN-1/`. Any other path fails the
  check. The `README.md` entry shows only the first paragraph's last line
  rewrapped plus one added line.
- `sed -n '1,8p' README.md` shows the sentence inside the first paragraph,
  with no blank line between it and the text before it.
- No local `pytest` run. A README edit cannot affect the tests, and
  `.factory/testing.md` makes the `pytest` layer `runBy: canonical-gate`: it
  is credited from the CI run on the merge request, which runs anyway. It does
  not ask for a local run.
