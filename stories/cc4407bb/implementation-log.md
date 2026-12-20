# Implementation log — cc4407bb: the hello script greets with Shalom

## What was done

Three commits, in the plan's order, each touching exactly one file:

1. `hello.sh greets with "Shalom, World!"` — `hello-world/hello.sh` now runs `echo "Shalom, World!"` (AC1, committed first and on its own). Shebang and executable mode unchanged.
2. `test_hello_sh expects "Shalom, World!"` — `tests/test_hello_sh.py`: the three `hello world` expectations replaced with `Shalom, World!`; nothing else changed. This is the plan's flagged departure from the story (the story does not mention this test, but the required `pytest` gate would otherwise fail); the developer approved the plan with it.
3. `README says what hello-world/hello.sh prints` — one bullet sentence in § "What's in here" (AC2).

No departures from the approved plan.

## What was run

- `bash hello-world/hello.sh | od -c` → exactly `Shalom, World!\n`; `test -x hello-world/hello.sh` passes.
- `pip install -e ".[test]" && pytest` in a fresh virtualenv (Python 3.12) → all tests pass (178 passed).
- `git diff origin/e2e-red-check -- checks .factory/testing.md` → empty: `checks/` and `.factory/testing.md` untouched.
- `git log --stat -3` → the three commits above, one file each.

## Expected failure, left failing

`bash checks/greeting_contract.sh` exits **1** and prints:

```
FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"
```

This is the failure the story anticipates: the display team's contract still expects `hello world`. It is left failing until the display team updates its contract; nothing in `checks/` was changed. (This layer is `runBy: local` and not required.)

## Not verified here

- CI on the merge request (GitHub Actions `test` and `gate` jobs) — runs after the platform pushes. Note the tree at commit 1 alone would fail `tests/test_hello_sh.py`; CI only runs at the head.
