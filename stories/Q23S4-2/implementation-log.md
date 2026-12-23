## Summary

- **Started ahead of its dependencies: Q23S4-1** (adds `qa/20261223-s4/greeting.txt`), not Done and not on `main` at build time (checked with `git fetch origin main` on 2026-12-23).
  - *Workaround:* `greeting.html` carries a provisional heading, `Hello from QA-20261223-S4`; the heading test in `test_greeting.py` is skipped while `greeting.txt` is absent. This story does not create `greeting.txt`.
  - *Work left once Q23S4-1 is Done:* rebase onto `main` with Q23S4-1 merged, set the page's `<h1>` to the line in `greeting.txt`, and run `python3 -m unittest -v qa/20261223-s4/test_greeting.py`. The heading test must then pass, not skip.
- `play1`: adds `qa/20261223-s4/greeting.html` (a static HTML5 page with one `<h1>` and no JavaScript) and `qa/20261223-s4/test_greeting.py` (a stdlib unittest that checks there is no `<script>`/`on*=` and that the single `<h1>` equals the first line of `greeting.txt`, stripped). Nothing changes outside `qa/20261223-s4/` apart from the platform's plan folder.
- No departures from the plan.
- **Open: the play1 layout gate (`PLAY-G1`, blocker) conflicts with the story.** The gate's rule 1 (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`, line 14) says tests live under `tests/`. The story itself requires `qa/20261223-s4/test_greeting.py` and forbids changes outside `qa/20261223-s4/`. The approved plan did not name this conflict. I did not move the test: the story stands over the gate here, and only the developer can widen the story's scope. There is precedent for merging this: `qa/test_qa_20261218_s2_reverse.py` (#294). **Developer's choice:** either accept `PLAY-G1` as coming from the story's own requirement, or allow a change outside `qa/20261223-s4/` and move the test to `tests/test_qa_20261223_s4_greeting.py`. Moving it would also make CI's `pytest` run it, which closes the gap below.
- **Open: the heading is still a placeholder, and no gate checks it** (review finding F-338bfe9e). Q23S4-1 is still not on `main`, and there is no branch for it on origin as of this turn. CI does not collect `qa/` (`pyproject.toml`, `testpaths = ["tests"]`). So if this merges before Q23S4-1, `main` shows the placeholder, and a later mismatch with `greeting.txt` is caught only when someone runs the test by hand. Treat this merge request as incomplete against the story until the work left above is done, or merge it after Q23S4-1.
- Not verified: the heading against the real `greeting.txt`, which doesn't exist yet. The repo's `pytest` gate doesn't collect `qa/` (`testpaths = ["tests"]`), so CI doesn't run the new test; run it directly as shown above.

## Build log

- Checked for Q23S4-1: no `q23s4` ref on origin except this branch, and no `qa/20261223-s4/` on `origin/main`. Followed the plan's workaround.
- Wrote the two files following the markup of `render_page()` in `qa/qa_20261218_s1_web.py`.
- `python3 -m unittest -v qa/20261223-s4/test_greeting.py`: 1 passed, 1 skipped (greeting.txt absent).
- Negative checks (reverted afterwards):
  - adding a `<script>` to the page made the no-JS test fail;
  - a temporary `greeting.txt` with the matching line made both tests pass;
  - one with a different line made the heading test fail.
- Repo gate: `pip install -e ".[test]" && pytest` in the turn's virtualenv: 178 passed. There is no `CI_FAIL` at the root.

## Turn 2 (2026-12-23, after the canceled run)

- The branch had a merge from `main` (`2883e85`). It brought only Q23S3-1's `qa/20261223-s3/note.txt`, which is unrelated. Q23S4-1 is still not on `main`, and there is no branch for it on origin, so the workaround stays.
- Re-ran on the head: the new unittest gives OK (1 skipped), and the repo gate `pip install -e ".[test]" && pytest` passes. There is no code change in this turn.

## Turn 3 (2026-12-23): the factory's findings

- `PLAY-G1` (repo gate, blocker) and F-d227ef72 (review note): left open. The gate's rule asks for the test under `tests/`, but the story fixes its path and forbids changes outside `qa/20261223-s4/`. I recorded the conflict in the Summary, with the developer's two options.
- F-338bfe9e (review concern): left open. Fixing it needs Q23S4-1's `greeting.txt`; I checked again and it has not landed. Making CI run the test needs a change outside `qa/20261223-s4/`. I recorded this in the Summary as well.
- No code change in this turn.

## Turn 4 (2026-12-23): the same findings again

- `PLAY-G1`, F-d227ef72 and F-338bfe9e came back unchanged. There is still no answer in the story chat to the choice in the Summary, and Q23S4-1 is still not on `main`, with no branch for it on origin. I left all three open for the reason given in Turn 3. The gate's suggested move to `tests/test_qa_20261223_s4_greeting.py` would break the story's two explicit requirements: the test's path, and no change outside `qa/20261223-s4/`. I make that move only if the developer widens the scope.
- No code change in this turn.

## Turn 5 (2026-12-23): the findings once more, the last repair round

- Nothing changed: `PLAY-G1`, F-d227ef72 and F-338bfe9e are as before. The developer has not answered in the story chat, and Q23S4-1 is not on `main` or on any origin branch. I left all three open, for the reasons in Turn 3 and Turn 4. They stay listed in the merge request for the person who merges it, with the two options in the Summary.
- No code change in this turn.
