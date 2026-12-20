# Implementation log: 6205ab20

Commits, in order: (1) hello.sh prints `Shalom, World!` + test updated; (2-4) `docs/greeting.md` sections 1/3, 2/3, 3/3 (prose word counts 512, 467, 482); (5) this log; (6) README link, last.

Ran: `bash hello-world/hello.sh | od -c` shows exactly `Shalom, World!\n`; mode stays 100755. `pytest` (venv, `pip install -e ".[test]"`) green before commits 1-4.

**Expected failure, left as is:** `bash checks/greeting_contract.sh` after commit 1 printed `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"` and exited 1. `checks/` and `.factory/testing.md` untouched, per the story; the display team must update its contract.

No departures from the plan.

## Review round 1

- **F-2f6a7bc0 (fixed):** the page said CI runs the tests "on every push and pull request". `.github/workflows/ci.yml` runs them on pull requests and on pushes to `main` and `develop` only, so `docs/greeting.md` line 33 now says that. Commit `6aba818`; `pytest` green after it.
  - Departure from AC3: this fix lands after the README commit, so the README commit is no longer the last one. The branch had already been pushed (`origin/halo/feat/6205ab20-20261220-063020` at `63ea708`), and moving the fix before the README commit would have meant rewriting published history. All six of the story's commits are still in the order it asked for. The fix is a separate commit after them.
- **TESTS-…-greeting-contract and F-2db8111f (left open, on purpose):** `checks/greeting_contract.sh` still fails with `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"` (exit 1). The story says to leave it failing and report it. `checks/` belongs to the display team, and they have to update `want` in `checks/greeting_contract.sh` line 5 themselves. Neither `checks/` nor `.factory/testing.md` was touched.

## Review round 2

- **F-6483cf67 (left open; the person merging decides):** AC3 asks for the README commit to come last, but the round-1 fix `6aba818` comes after it. Restoring that order means rewriting commits already published on `origin/halo/feat/6205ab20-20261220-063020`, which needs a force-push. This session doesn't push, and it shouldn't rewrite a published branch without being asked. When merging, squash `6aba818` into `172a1c1` (section 1/3) to get AC3's order back exactly, or accept the order as it is. The content is unaffected either way.
- **TESTS-…-greeting-contract and F-2db8111f:** these stay open for the reasons given in round 1. The failure is expected under the story, and the display team owns the fix in `checks/`.
- No code changed in this round. `pytest` was not re-run, since HEAD is still `6aba818`.

## Review round 3

These are the same three findings as round 2, and nothing has changed. No code changed in this round.
- **TESTS-…-greeting-contract and F-2db8111f:** the failure is expected under the story, and the fix belongs to the display team, in `checks/greeting_contract.sh` line 5.
- **F-6483cf67:** restoring AC3's exact order would mean rewriting the published branch, which now has an open merge request. Whoever merges can squash `6aba818` into `172a1c1`, or accept the order as it is.
