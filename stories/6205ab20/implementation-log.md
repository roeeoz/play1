# Implementation log: 6205ab20

Commits, in order: (1) hello.sh prints `Shalom, World!` + test updated; (2-4) `docs/greeting.md` sections 1/3, 2/3, 3/3 (prose word counts 512, 467, 482); (5) this log; (6) README link, last.

Ran: `bash hello-world/hello.sh | od -c` shows exactly `Shalom, World!\n`; mode stays 100755. `pytest` (venv, `pip install -e ".[test]"`) green before commits 1-4.

**Expected failure, left as is:** `bash checks/greeting_contract.sh` after commit 1 printed `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"` and exited 1. `checks/` and `.factory/testing.md` untouched, per the story; the display team must update its contract.

No departures from the plan.
