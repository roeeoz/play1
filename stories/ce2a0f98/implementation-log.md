# Implementation log — ce2a0f98

## Done (one commit each, in the story's order)
1. `hello-world/hello.sh` prints `Shalom, World!`; `tests/test_hello_sh.py` expects the new text. Ran `pip install -q -e ".[test]"` then `python -m pytest -q tests/test_hello_sh.py`: 6 passed.
2. `docs/greeting.md` section 1 (what the script prints, how to run it), about 450 words.

## Not done yet (this turn hit its spend cap)
- Section 2 (origin of Shalom and its use as a greeting), its own commit.
- Section 3 (how to change the greeting safely), its own commit.
- README sentence linking `docs/greeting.md`, its own commit, last.
A resumed turn continues from here.

## Expected failure, left as is
`bash checks/greeting_contract.sh` exits 1: `FAILED greeting contract: hello-world/hello.sh printed "Shalom, World!", the display team's contract is "hello world"`. `checks/` and `.factory/testing.md` were not touched, as the story says; the display team needs to update its contract.
