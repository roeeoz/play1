# PLAY2-152 — hello.txt greeting file

## Context
Epic PLAY2-151 (QA run) adds two greeting files under `qa/20261223b-s1/`. This story (US-01) adds only `hello.txt`: a friendly greeting on the first line, followed by what the attached `conventions.md` requires (R1, R3, risk RK1). The sibling PLAY2-153 adds `goodbye.txt` independently; no dependency between them.

## The change — repo `play1`
Create one new file, `qa/20261223b-s1/hello.txt`. The folder does not exist yet, and no file in the repo uses that name, so creating the file creates the folder. The exact content is two lines, each ending in `\n` (LF, UTF-8, no BOM, no trailing blank line):

```
Hello from Halo.
ZEBRA-7F41-KUMQUAT
```

Nothing else in the repo changes.

## The decisions
- **Line 1** is the greeting exactly as the product owner typed it: `Hello from Halo.`. It is friendly, which is the PO's answer, and it stays first, which is the PO's answer to Q1.
- **Rules in `conventions.md`.** The attachment (`epics/PLAY2-151/inputs/bae29a3a-conventions.md`, 7 lines, read in full) has a heading and exactly two rules:
  1. Every text file the epic creates ends with a last line that holds the team's sign-off mark, `ZEBRA-7F41-KUMQUAT`.
  2. File names are lower case with dashes.

  It has no other rule. The sign-off rule gives line 2, the last line. With no other required content, the file is exactly two lines.
- **File name.** `hello.txt` is all lower case and is a single word, so it needs no dash. On our reading it meets rule 2 unchanged. The PRD (§7) marks this assumption "(to confirm)" and names the product owner as the one who confirms it. That confirmation is still open on the product owner's side, and the plan does not record it as confirmed. If the PO renames the file, only the path above changes.
- **`extra-notes.md` is not applied.** The PO wrote that it "applies to US-02 (goodbye.txt) only", and this story's description names only `conventions.md`. The attachment's own text, however, says its rule (a second line) applies to "each file". This conflicts with the PO's scoping. The plan follows the PO's message and the story, and the conflict is raised with the developer. If the PO wants it here too, its line goes between the greeting and the sign-off. The sign-off stays last, as `conventions.md` requires.

## The tests
No new test is added. The story's scope is this one file ("outside the story: any other file or script"). The repo's gate, declared in `.factory/testing.md` (`test-gate: pytest`, `local-test-gate: pip install -q -e ".[test]" && pytest`), runs pytest over the `testbed_utils` package, and this file does not touch the package. Checks during the build:
- `printf 'Hello from Halo.\nZEBRA-7F41-KUMQUAT\n' | cmp - qa/20261223b-s1/hello.txt` succeeds.
- `pip install -q -e ".[test]" && pytest` still passes. This is the canonical gate, and it is unchanged.

## Left out
- `qa/20261223b-s1/goodbye.txt`, which is PLAY2-153.
- Any test, script or other file around the greeting.
- A `CI_FAIL` file at the repo root, which is not created.

## Departures from the story
There are none in content. Two points stay open on the product owner's side and do not block the build:
- the file-name confirmation in PRD §7;
- the `extra-notes.md` scoping conflict.
