# Implementation log — 7bba584f: the hello script greets with Shalom

## What was done (one commit per step, in the plan's order)

1. `7993cf6` — `hello-world/hello.sh` now runs `echo 'Shalom, World!'`. The shebang and mode `100755` are unchanged. This is the first commit and changes only this file (AC1).
2. `0031ee9` — `tests/test_hello_sh.py`: the expected output in `test_prints_hello_world` and `test_exact_output_no_extra_whitespace` is now `Shalom, World!`. This departs from the story, as the plan flagged: without it the required pytest CI job would fail.
3. `dbf6f68` — `README.md`, § "What's in here", gains one sentence: ``- `hello-world/hello.sh` prints exactly `Shalom, World!`.`` (AC2).

Nothing in `checks/` or `.factory/` was changed (`git diff origin/e2e-red-check...HEAD -- checks .factory` is empty).

## What I ran

- `bash hello-world/hello.sh | od -c` gives exactly `Shalom, World!\n`.
- `pip install -e ".[test]" && pytest`: 178 passed.
- `bash checks/greeting_contract.sh` **fails, as expected** (exit 1): `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"`. Per the story this stays failing until the display team updates its contract. It is the non-required `greeting-contract` layer in `.factory/testing.md`.

## Notes

- The build session hit its spend cap twice before the first commit. Neither interrupted attempt had changed anything (checked with `git status` and `git log`), so the work went on from step 1.
