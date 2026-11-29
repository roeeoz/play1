# Work-item breakdown — e2e-judge-per-journey: a --version flag prints the CLI's version

| # | Ref | Title | Depends on |
|---|---|---|---|
| 1 | t1 | Add the play1 command with --version, version derived from pyproject.toml |  |

The fenced JSON below is the machine-readable breakdown the platform materializes on approval. Edits must keep it valid JSON with the same schema.

```json
[
  {
    "ref": "t1",
    "repoId": "0fcb6992-968b-4373-a63d-0575b37433ef",
    "title": "Add the play1 command with --version, version derived from pyproject.toml",
    "summary": "**Intent:** Ship a new `play1` console command whose only capability is `--version`, and make `pyproject.toml` the single place the version is written: `testbed_utils.__version__` and the CLI output both derive from the installed distribution's metadata. One PR in roeeoz/play1, which owns the package, its scripts and its tests.\n\n**Owns:** `pyproject.toml` (one new `[project.scripts]` entry only), `src/testbed_utils/__init__.py` (the `__version__` line only), new module `src/testbed_utils/play1_cli.py` (name may differ, must be under `src/testbed_utils/`), new `tests/test_play1_cli.py`.\n**Consumes (unchanged):** the existing scripts' modules (`src/testbed_utils/hello.py`, `numsummary.py`, `pdfutils.py`, `src/guestbook/app.py`), `tests/test_hello_cli.py` as the test pattern, `.factory/testing.md` and `.github/workflows/ci.yml` as the gate.\n\n**Acceptance criteria:**\n- After `pip install -e \".[test]\"`, a `play1` command is installed alongside `pdf-extract`, `testbed-num-summary`, `testbed-hello` and `guestbook`; those four entries and their behaviour are unchanged.\n- `play1 --version` writes exactly `play1 0.1.0` plus a newline to stdout, nothing to stderr, exit code 0; no `v` prefix; the name is always lowercase `play1` regardless of the invoked program name.\n- `play1` with no arguments writes exactly `usage: play1 [--version]` plus a newline to stdout, nothing to stderr, exit 0.\n- `play1 --help` and `play1 -h` write the same single usage line to stdout, nothing to stderr, exit 0.\n- Any other argv — e.g. `--foo`, `extra`, `-V`, an abbreviation such as `--vers`, `--version=x`, `--version` followed by any further argument, an empty-string argument — writes nothing to stdout, exactly one line `play1: error: unrecognized arguments: <the arguments joined by single spaces>` to stderr, exit code 2 (argparse's default two-line usage+error output and prefix-abbreviation matching must not leak through).\n- The string `0.1.0` appears in `pyproject.toml` and nowhere under `src/`; `testbed_utils.__version__` still exists, is a str equal to the installed `testbed-utils` distribution's version (today `0.1.0`), and equals the version `play1 --version` prints.\n- If the distribution metadata is not found (package imported without being installed), `import testbed_utils` still succeeds and `__version__` is `0+unknown`.\n- `tests/test_play1_cli.py` runs under `pytest` and covers: the exact `--version` line and exit 0; the no-argument usage line; `--help`; the refused-argument cases above (stdout empty, one stderr line, exit 2); `__version__` equal to the metadata version and to the CLI's printed version; and one subprocess run of the installed `play1 --version` console script asserting stdout `play1 0.1.0\\n`, empty stderr, exit 0.\n- `pip install -e \".[test]\" && pytest` passes with the whole existing suite green; layout gate holds (Python under `src/`, tests under `tests/`, no file over 200 KB); no CI file changes.",
    "dependsOn": [],
    "requirementRefs": []
  }
]
```
