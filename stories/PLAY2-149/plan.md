# PLAY2-149 — `boker.py`: print "בוקר טוב", support `--help`

## Context

Epic PLAY2-148 (PRD R1–R4, risk RK1). Internal developers run project scripts,
often inside shell substitution (`$(...)`), so the script prints only what was
asked. This story adds one file. Its README is PLAY2-150, which this story
blocks. This story is blocked by nothing.

The one-line `--help`, the refusal of other flags (stderr, exit 2) and the
UTF-8 output come from the story and from the PRD's project rule for scripts.
The product owner approved that PRD (v2), so the plan treats them as required.

## The change — `roeeoz/play1`

Create one file, **`qa/20261223b-s2/boker.py`**, in a new directory. Nothing
else changes: no `pyproject.toml` entry, no tests, no `.factory/testing.md`
change, no README.

Behaviour (`args = sys.argv[1:]`):

| Invocation | stdout | stderr | exit |
| --- | --- | --- | --- |
| no arguments | `בוקר טוב` + newline | — | 0 |
| exactly `--help` | the help line + newline | — | 0 |
| any other argument (an unknown flag such as `--nope` or `-h`; see Departures) | nothing | one line: `boker.py: error: unrecognized argument: <first other arg>` | 2 |

## Decisions

- **No `argparse`.** Checked on Python 3.12: argparse's `--help` prints usage,
  a blank line, the description and an options list. Its error prints two
  lines (`usage: …` and `…: error: …`). The story needs exactly one line in
  each case, so the script reads `sys.argv` itself. `src/testbed_utils/hello.py`
  uses argparse; its pattern is not reused here for that reason.
- **Help line** (exact text; PLAY2-150 copies it verbatim). PRD §7 leaves the
  wording to development and marks it "לאישור". Approving this plan approves it:
  `שימוש: python3 qa/20261223b-s2/boker.py [--help] — מדפיס "בוקר טוב" לפלט הרגיל.`
- **UTF-8:** at start, `sys.stdout.reconfigure(encoding="utf-8")`, so the
  Hebrew is UTF-8 whatever the locale (e.g. `LANG=C`). The repo requires
  Python ≥3.10 (`pyproject.toml`); `reconfigure` needs 3.7+. The error message
  is ASCII, so stderr is left as it is.
- **Only `--help` is recognised.** `-h` is refused with exit 2, because the
  story names only `--help`.
- **Structure:** module docstring, constants `GREETING`, `HELP_LINE`, a
  `main(argv) -> int`, and `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`.
  Standard library only (`sys`). No colours, no extra output.

## Tests

Manual only, as the product owner decided (PRD §7, RK1). `.factory/testing.md`
declares the gate as `pytest`, and `pyproject.toml` sets
`testpaths = ["tests"]`, so `qa/` is not collected. The build runs these and
records the output in its log:

```
python3 qa/20261223b-s2/boker.py; echo "exit=$?"            # בוקר טוב, exit=0
python3 qa/20261223b-s2/boker.py --help; echo "exit=$?"     # the help line, exit=0
python3 qa/20261223b-s2/boker.py --help | wc -l              # 1
python3 qa/20261223b-s2/boker.py --nope; echo "exit=$?"     # one stderr line, exit=2
python3 qa/20261223b-s2/boker.py --nope 2>/dev/null | wc -c # 0
LANG=C python3 qa/20261223b-s2/boker.py | od -c | head -2    # UTF-8 bytes (327 221 …)
echo "[$(python3 qa/20261223b-s2/boker.py)]"                 # [בוקר טוב]
```

## Left out

- The README (`qa/20261223b-s2/README.md`), which is PLAY2-150.
- Automated tests and any change to `.factory/testing.md`, by the product owner's decision.
- Formatting or colours, external libraries, and a console-script entry in `pyproject.toml`.

## Departures from the story

- The story covers only "another flag". The plan also refuses a positional
  argument and `--help` combined with anything else, with the same message and
  exit 2. The script takes no arguments, and ignoring them silently would
  print a greeting for a mistyped call.
