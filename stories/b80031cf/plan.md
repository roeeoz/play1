# Plan — e2e-connectors greeting script (story b80031cf)

## Context
The story asks for `tools/greet_connectors.py`, a script of a few lines that prints one greeting, plus a pytest. The greeting is the he-IL text from the attached workbook “greetings.xlsx”.

## The greeting, and how it was checked
The greeting is in the workbook “greetings.xlsx”, sheet **Texts**, row 212. Cell `A212` is `he-IL` and cell `B212` is **`Shalom Halo 7391`**.

I checked the raw file as well as the reader's output:
- **Sheets:** the file has two worksheets, `About` (4 text cells) and `Texts` (518 text cells).
- **Strings:** every string is stored inline in the worksheet. The file has no shared-strings table, so no other copy of the text exists. The XML of B212 is `<t>Shalom Halo 7391</t>`, with no leading or trailing whitespace.
- **Formatting:** the file has no styles part, so no cell formatting changes how a value displays.
- **No other he-IL row:** I searched every text cell on both sheets, ignoring case, for `he`, `iw`, `heb`, a trailing `il` and any Hebrew character. The only match is `he-IL` in `Texts!A212`. The file holds only ASCII characters, so it contains no Hebrew text, and `Shalom Halo 7391` is exactly what the cell holds. It is not a transliteration of Hebrew text.

**Build step 0:** before writing code, the build checks the value again from the file with the inputs helper:
- `read-input.py find <file> he-IL` must report only `Texts!A212`.
- `read-input.py sheet <file> --sheet Texts --range A212:B212` must show `he-IL,Shalom Halo 7391`.

If either result differs, the build stops and reports. It does not guess.

## The change (repo `play1`, one commit on `halo/feat/b80031cf-20261223-174430`)

1. **New `tools/greet_connectors.py`** (the `tools/` folder is new):
   - a module docstring that names the source: “greetings.xlsx, sheet Texts, cell B212, code he-IL”;
   - a constant `GREETING = "Shalom Halo 7391"`;
   - `print(GREETING)` under `if __name__ == "__main__":`.

   It uses only the standard library and takes no arguments. It has no shebang, and the file keeps git's default mode (644).
2. **New `tests/test_greet_connectors.py`**: this follows the pattern in `tests/test_hello_sh.py`, which runs a script by path from the repo root with `subprocess`.
   - It runs `[sys.executable, str(REPO_ROOT / "tools" / "greet_connectors.py")]`.
   - It asserts `returncode == 0`, `stdout == "Shalom Halo 7391\n"` and `stderr == ""`.
   - `pyproject.toml` already sets `testpaths = ["tests"]`, so `pytest` picks the test up without any config change.

## Decisions
- **The greeting is hardcoded and the workbook is not read at runtime.** The story asks for "a few lines", and nothing in the repo reads Excel files:
  - `pyproject.toml` declares only `pypdf` and `flask>=3` as dependencies, plus `pytest` for tests;
  - `git grep openpyxl` finds nothing outside the story folder.

  The workbook lives under `stories/b80031cf/inputs/`, which is the story's record, not product data. The docstring cites the cell so the value can be traced.
- **The test runs the script through `sys.executable`**, so it needs no shebang and no executable bit.
- **`tools/` is not packaged.** It gets no `__init__.py` and no `[project.scripts]` entry: the story names a script path, not a console command.

## Tests / verification
- Locally: `pip install -q -e ".[test]" && pytest`. This is the repo's gate, from `.factory/testing.md`. The full suite must pass, including the new test.
- Run `python3 tools/greet_connectors.py` and check that it prints exactly `Shalom Halo 7391`.
- CI: the `test` job in `.github/workflows/ci.yml` runs the same `pytest`.

## Left out
- No parsing of the workbook, no language-code argument and no other greetings. The story asks for one greeting.
- No README change.
- No change to the files under `inputs/`.

## Departures from the story
None.
