# PLAY2-153 — goodbye.txt in the QA round's folder

## Context
Story PLAY2-153 (US-02 of epic PLAY2-151, R2 + R3): add a friendly goodbye file in
`qa/20261223b-s1/`. Its first line is fixed by the product owner. The lines after it come from the two
attached documents, conventions.md and extra-notes.md (`epics/PLAY2-151/inputs/`), which the
product owner said apply to this story.

## The change — repo `play1`
Create **`qa/20261223b-s1/goodbye.txt`**. The folder is not on `main` today. Sibling story PLAY2-152 also creates it,
for `hello.txt`, so it may already exist at merge time. That causes no conflict, since the two stories add different files. The file holds exactly
three lines, each ending in `\n`, with no blank lines:

```
Goodbye from Halo.
TEAL-93XQ-OTTER
ZEBRA-7F41-KUMQUAT
```

- Line 1: the greeting, verbatim from the story. It stays first, as the product owner answered for Q1.
- Line 2: the colour of the season, from extra-notes.md ("the second line names the colour of the season").
- Last line: the team sign-off mark, from conventions.md ("must end with a last line holding the sign-off mark").
- Naming: conventions.md says "File names are lower case with dashes." `goodbye.txt` is one lower-case word, so it
  needs no dash. The PRD (§7) still marks this as an assumption awaiting the product owner's confirmation; the plan keeps the name.

These are all the rules in both documents. The plan read both in full: conventions.md has the sign-off rule, its value and
the naming rule; extra-notes.md has the line-2 rule and its value. Neither asks for a header, an encoding or a line limit.

No other file changes.

## Decisions
- Line 2 holds the colour value alone, `TEAL-93XQ-OTTER`, without the label "Colour of the season:".
  It is the shortest reading of "names the colour", and it matches the bare value the conventions
  use for the sign-off line.
- The file ends with a single trailing newline after the sign-off line, so the sign-off is the last line.

## Tests
- No pytest test. This is a static data file, and the earlier QA folders (e.g. `qa/20261223-s3/`) have none.
  The repo gate (`pip install -e ".[test]" && pytest`, `.factory/testing.md`) must still pass, and
  nothing in it is touched.
- Check by hand: `cat -A qa/20261223b-s1/goodbye.txt` shows exactly the three lines above, each ending in `$`.

## Left out
- `qa/20261223b-s1/hello.txt` belongs to the sibling story PLAY2-152 (branch `halo/feat/play2-152-…`), so it is not added here.
- No script or other file.

## Departures from what was asked
- **Reading of line 2:** extra-notes.md says the second line "names the colour of the season". The plan writes the bare value
  `TEAL-93XQ-OTTER`, without the label "Colour of the season:". This is the plan's reading, not something the document states.
- **Traceability gap:** the product owner said extra-notes.md applies to this story, and the story includes it. But PRD v2
  never names it: R3 and §5 cover conventions.md only. So line 2 traces to the product owner's message and the story,
  not to a PRD requirement. The plan follows the story; the PRD would need an update to cover it.
