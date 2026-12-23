## Summary

- **play1**: added `qa/20261223-s4/swatch.html`. It is a static HTML5 page with no JavaScript and nothing loaded from outside the file. It has the heading "QA S4 swatch" and three 120×120 boxes labelled Red (`#d32f2f`), Green (`#388e3c`) and Blue (`#1976d2`). Also added `qa/20261223-s4/test_swatch.py`, a stdlib `unittest` that checks for the heading and the three labels. Nothing outside `qa/20261223-s4/` changed, apart from the platform's own `stories/4cde86fb/` files.
- **Departure from the plan:** the screenshot is **not** committed as `qa/20261223-s4/swatch.png`. The platform's instructions for this build say to save screenshots in its screenshot folder, where they are kept on the story next to the merge request, and never to commit them to a repository. That also covers the plan's reason for committing it ("outlasts the build pod"). The screenshot is attached to the story as `qa-s4-swatch-page.png`.
- **Verified:** the test passes (2 tests, 3 subtests), both from the repo root and from another directory. The screenshot shows the heading and the three coloured, labelled boxes. The repo's `pytest` gate passes.
- **Not covered by CI:** `pyproject.toml` sets `testpaths = ["tests"]`, so pytest and CI do not collect the new test. Run it with `python3 qa/20261223-s4/test_swatch.py -v`. Wiring it into CI would need a change outside the folder, which the story forbids.
- **Left open: gate finding PLAY-G1 (blocker). This needs a decision from you.** The `play1.claims-dev:repo-gate` rule 1 says tests live under `tests/`. The story says the opposite: put the test "beside" the page as `qa/20261223-s4/test_swatch.py` and "change nothing outside qa/20261223-s4/". Moving the test into `tests/` would break the story's explicit instructions, and keeping it breaks the gate's rule. That choice belongs to the story's owner, not to the build. There are two ways forward: (a) the project owner allows a `qa/` exception to the layout rule, or (b) the story is changed to allow `tests/test_qa_20261223_s4_swatch.py`, which would read `qa/20261223-s4/swatch.html`. With (b), pytest would also collect the test. The gate was not suppressed or weakened.
- **Left open: note F-4e1b44c9** (the plan still describes a committed `swatch.png`). This is the departure recorded above. The plan is the approved document, so the build does not edit it. The screenshot is attached to the story.

## Log

1. Wrote `swatch.html` and `test_swatch.py` as the plan describes.
2. `python3 qa/20261223-s4/test_swatch.py -v` from the repo root: 2 tests OK. Run again from `/tmp`: OK, so the path resolution works from any directory.
3. Screenshot: `playwright screenshot --viewport-size=600,300 file://$PWD/qa/20261223-s4/swatch.html <screenshot dir>/qa-s4-swatch-page.png`. Opened it and checked it: the heading and the red, green and blue boxes with white labels all show.
4. Repo gate, in the turn's virtualenv: `pip install -q -e ".[test]" && pytest -q`: all tests passed.
5. `git diff --stat main...HEAD`: only `qa/20261223-s4/*` and the platform's `stories/4cde86fb/*` files.

### Turn 2: the factory's checks

6. PLAY-G1: read the gate's rules (`plugins/.../repo-gate/SKILL.md`). Rule 1 has no exception for `qa/`, and the story requires the test inside `qa/20261223-s4/`. These conflict, so the code was left unchanged and the conflict is put to the developer (see Summary).
7. F-4e1b44c9: no change. The departure is already recorded, and the plan is not the build's to edit.

### Turn 3: the factory's checks again

8. The same two findings came back unchanged, and the developer has not decided on PLAY-G1 yet. The story's text still requires the test beside the page and nothing outside `qa/20261223-s4/`, so the test was not moved. Both findings stay open for the reviewer, as recorded in the Summary. Once the story or the gate's rule changes, moving the test is a one-file change.
