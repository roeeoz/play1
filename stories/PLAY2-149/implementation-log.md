## Summary

- `roeeoz/play1`: adds one file, `qa/20261223b-s2/boker.py` (Python 3, standard library only). With no arguments it prints `בוקר טוב` in UTF-8 and exits 0. With exactly `--help` it prints one help line and exits 0. Any other argument prints nothing on stdout, one error line on stderr, and exits 2.
- Help line (PLAY2-150 copies it verbatim): `שימוש: python3 qa/20261223b-s2/boker.py [--help] — מדפיס "בוקר טוב" לפלט הרגיל.`
- No departures from the plan. As the plan says, the script also refuses `-h`, positional arguments and `--help` combined with anything else.
- Repo gate finding **PLAY-G1** (Python source outside `src/`) is still open and needs a person to decide it. The product owner chose the path `qa/20261223b-s2/boker.py` (PRD R1, story PLAY2-149), and `main` already has Python files under `qa/`. There are two ways to close it: add a `qa/` exception to the layout rule, or have the product owner change the path. The file was not moved.
- Tested by hand only, as the product owner decided. The `pytest` gate in `.factory/testing.md` (`testpaths = ["tests"]`) does not collect `qa/`, and that file is unchanged. The automated gate does not check this script (risk RK1).

## Log

### Build (turn 1)

- Wrote `qa/20261223b-s2/boker.py` following the plan: `GREETING`, `HELP_LINE`, `main(argv) -> int`, and `sys.stdout.reconfigure(encoding="utf-8")`. No argparse, because its help and error output take several lines.
- Ran the plan's manual checks with Python 3.12.15:
  - no args → `בוקר טוב`, exit 0
  - `--help` → the help line, exit 0; `--help | wc -l` → 1
  - `--nope` → stderr `boker.py: error: unrecognized argument: --nope`, exit 2; stdout byte count 0
  - `-h`, `foo`, `--help x`, `--help --help` → one stderr line each, exit 2
  - `LANG=C LC_ALL=C PYTHONIOENCODING=ascii` → stdout bytes `327 221 327 225 …` (UTF-8)
  - `echo "[$(python3 qa/20261223b-s2/boker.py)]"` → `[בוקר טוב]`
  - `python3 -m py_compile` → OK
- Did not run `pytest`: no package or test code changed, and the gate does not collect `qa/`.
- Not verified: Python versions other than 3.12. (Turn 2 lowered the floor to 3.7; see below.)

### Fix round 1 (turn 2)

- F-b4f7d6b4 (fixed): when every argument is `--help` (`--help --help`), the error message now reads `boker.py: error: --help takes no other arguments` instead of calling `--help` unrecognized. It is still one stderr line and still exits 2. All other refusals keep `unrecognized argument: <first non---help arg>`.
- F-74d44aa3 (fixed): added `from __future__ import annotations`, so the `list[str]` annotation is not evaluated. The script now loads on Python 3.7 and later (the floor set by `sys.stdout.reconfigure`). Not run on 3.7 or 3.8 here, because only 3.12 is available.
- PLAY-G1 / F-ca3a723e (left open, needs a person): the repo gate's rule 1 wants Python source under `src/`. The product owner named the path `qa/20261223b-s2/boker.py` explicitly, and the gate itself says not to move the file without a decision. Moving it would also break PLAY2-150, which documents this path. A person decides: either add a layout-rule exception for `qa/`, or have the product owner change the path.
- Re-ran the manual checks on Python 3.12.15, all as expected:
  - no args → `בוקר טוב`, exit 0
  - `--help` → the help line (1 line), exit 0
  - `--nope`, `-h`, `foo`, `--help x` → `unrecognized argument: …`, exit 2, empty stdout
  - `--help --help` → `--help takes no other arguments`, exit 2
  - `LANG=C`/`PYTHONIOENCODING=ascii` → UTF-8 bytes
  - `$(...)` → `[בוקר טוב]`
- The help line is unchanged, so PLAY2-150 is not affected.

### Fix round 2 (turn 3)

- Only PLAY-G1 and F-ca3a723e are still open. They are the same issue: the repo gate's rule 1 (Python under `src/`) against the path the product owner approved, `qa/20261223b-s2/boker.py`. The gate itself says the build should not move the file, and a person has to decide. Either add a `qa/` exception to rule 1, or have the product owner change the path (PLAY2-150 documents this path too). No code changes in this turn.
