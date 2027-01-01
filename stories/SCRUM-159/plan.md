# SCRUM-159 — e2e-writes-story: farewell script

## Context

SCRUM-159 asks for a shell script `e2e-writes/farewell.sh` that prints one farewell line and exits 0. "Nothing else in the repository changes." The ticket has no epic and no web links.

In Jira, the ticket is **blocked by SCRUM-158**, "e2e-writes-blocker: agree the wording of the farewell line". On 2026-12-30, SCRUM-158 was in status *Idea*, so it is not Done.

The repository is `play1-79db628f23`. The work branch `halo/feat/scrum-159-20261230-151704` is at the same commit as `origin/e2e-writes-base` (775a728). The merge request goes into `e2e-writes-base`.

## The change

**play1-79db628f23**

| File | Change |
|---|---|
| `e2e-writes/farewell.sh` (new, git mode `100755`) | `#!/bin/bash` and one line, `echo "goodbye world"`. Nothing else. |

No other file in the repository is changed.

## Decisions

- **Wording `goodbye world`.** The story asks only for "one farewell line", and this is one. It matches `hello-world/hello.sh` (`hello world`). SCRUM-158 may still agree on other wording (see *Unfinished dependencies*).
- **The line goes to stdout**, not stderr; the developer confirmed this on 2027-01-01.
- **Same style as `hello-world/hello.sh`.** The script has a `#!/bin/bash` shebang and a single `echo`. The executable bit is committed in git; if the file system loses it, run `git update-index --chmod=+x e2e-writes/farewell.sh`.
- **No new pytest test,** because the story allows no other change. The repository's gate (`pytest`) therefore does not cover the script. The merge request description says a test like `tests/test_hello_sh.py` can be added if the story owner wants one.

## Tests

No test file is added (see Decisions). The build checks the script by hand, as described under Verification. The existing `pytest` suite must still pass. The diff does not touch it.

## Departures from the story

- **Halo's story files are also in the diff.** Halo commits `stories/SCRUM-159/plan.md`, the implementation log and `approval.json`, so the merge request has more files than the script. Every earlier Halo merge into this repository has the same files (for example `stories/PLAY-405/`). They are records of the process, not code. The merge request description says so too, so the story owner sees this departure.
- **The work goes ahead while the blocker is open.** The request that started this plan said that after the build, Halo opens the merge request into `e2e-writes-base`. It also said that an open blocker is recorded under *Unfinished dependencies* in the merge request's description. The workaround is described below.

## Left out

- Any change to `hello-world/`, `qa/`, `tests/`, `pyproject.toml`, CI or the README.
- Arguments or options for the script.

## Unfinished dependencies

*(This section goes into the merge request's description.)*

- **SCRUM-158 — agree the wording of the farewell line** (status *Idea* on 2026-12-30; blocks SCRUM-159)
  - **Workaround:** `e2e-writes/farewell.sh` prints the provisional line `goodbye world`.
  - **Left once it is Done:** if the agreed wording is different, replace the text in the script's one `echo` line. No other file changes.

## Verification

```bash
cd play1-79db628f23
./e2e-writes/farewell.sh; echo "exit=$?"    # exactly one line, then exit=0
./e2e-writes/farewell.sh 2>&1 >/dev/null | wc -c   # 0 (nothing on stderr)
git ls-files -s e2e-writes/farewell.sh      # 100755
pip install -q -e ".[test]" && pytest       # existing suite still green
git status --porcelain                      # no build artefacts (*.egg-info, build/ are already in .gitignore)
git diff --stat origin/e2e-writes-base      # e2e-writes/farewell.sh plus Halo's stories/SCRUM-159/ files only
```

The plan contains no secrets.
