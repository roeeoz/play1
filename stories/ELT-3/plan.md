# ELT-3 — README says play1 is a sandbox the Halo factory writes to

## Context

Story ELT-3 asks that a visitor to play1 learn from the README's first
paragraph that the repository is a sandbox the Halo factory writes to.

`README.md` today opens with the heading `# Demerzel coding-phase testbed`
(line 1), a blank line, and then its first paragraph (lines 3–6), which
describes the repo as fixture content for testing the Demerzel agent and does
not mention Halo.

Done when:
1. The README says so in one sentence in its first paragraph.
2. No other file changes.

## Change

One file: `play1-79db628f23/README.md`.

Append one sentence, naming the repository as its subject, to the end of the
existing first paragraph (lines 3–6). Keep it in the same paragraph (no blank
line) and wrap at ~80 columns like the surrounding text:

> This repository is also a sandbox the Halo factory writes to.

Resulting paragraph:

```markdown
Fixture content for **deterministic coding-phase testing of the Demerzel agent**
(per `pdlc-infra/docs/plans/coding-phase-testing-plan.md`, option O6). It gives
the agent real branch/PR/push targets, real GitHub Actions CI classification,
and a deterministic fix loop — realism without flakiness. This repository is
also a sandbox the Halo factory writes to.
```

Decisions and assumptions (for the MR reviewer):
- **Append, don't rewrite.** The existing first paragraph stays word for word,
  with one sentence added at its end. This is the smallest change and the
  easiest to revert, and it keeps the Demerzel description.
- **Explicit subject.** The sentence says "This repository" rather than "It",
  so it can't be read as referring to the "Fixture content" earlier in the
  paragraph.
- **Heading unchanged.** `# Demerzel coding-phase testbed` is not part of the
  first paragraph and stays as it is.
- **Exactly one sentence**, plain text, with no link. The repo has no Halo URL
  to link to, and the story did not ask for one.
- **No test added.** The change is prose only. Nothing in the repo reads the
  README's content: `pyproject.toml` only names it as the package `readme`,
  four source docstrings (`src/testbed_utils/__init__.py`, `textutils.py`,
  `dateutils.py`, `src/guestbook/__init__.py`) only point to it, and nothing
  under `tests/` refers to it.

## Deviation from criterion 2 ("No other file changes")

The build changes only `README.md`, but the branch and its merge request will
also carry the story's plan folder `stories/ELT-3/` (plan.md,
implementation-log.md, and whatever else the platform adds). The platform
writes that folder after the build, and the build can't keep it off the branch
or out of the merge request. The repo's history shows this happens on every
story. For example, the last commit on `main`, `d2cb72a` (PLAY2-8), carries
`stories/PLAY2-8/{approval.json,implementation-log.md,plan.md,summary.md}`
next to its one code file. `stories/` already holds such folders for about 18
earlier stories.

So criterion 2 holds for every file the build writes, but the merge request
will not show `README.md` as its only changed file. This is a deviation from
the criterion as published, not a reading of it. It is called out here and in
the merge request so the reviewer can see it. If the folder must not land, the
reviewer can drop it before merging. The build itself creates or edits no file
other than `README.md`: no test, no doc, no changelog, no `CI_FAIL`.

## Verification

- `git diff --stat main...HEAD` lists `README.md` (1 line changed, 1 added)
  and otherwise only paths under `stories/ELT-3/`. The build checks that the
  full list contains no other path, and reports the `stories/ELT-3/` entries
  as the deviation above rather than filtering them out.
- Read the README's first paragraph and confirm it contains "This repository
  is also a sandbox the Halo factory writes to." and is still one paragraph.
- Run the repo's gate from `.factory/testing.md`:
  `pip install -q -e ".[test]" && pytest`. It should pass. The README is the
  package's `readme`, so the editable install also confirms the package still
  builds.
