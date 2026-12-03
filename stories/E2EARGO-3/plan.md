# E2EARGO-3 — to-do list CLI backed by a JSON file

## Context

Story E2EARGO-3 asks for a terminal to-do tool that keeps its items in a JSON
file and supports add, list, done, remove and due dates. Acceptance criteria:

1. A Python package with a `python -m` entry point and clear `--help`.
2. Every operation is its own function, with pytest unit tests that cover edge cases.
3. Bad input prints a clear error and exits with code 2.
4. `--json` prints the result as JSON.
5. The README documents the tool with examples.

Repo facts this plan relies on, all checked in the checkout:
- `pyproject.toml` uses a setuptools `src/` layout with
  `[tool.setuptools.packages.find] where = ["src"]`. `src/guestbook/` is a
  top-level package found this way, so a new `src/todo/` is installed with no
  pyproject change.
- `.factory/testing.md` says the only gate is
  `pip install -e ".[test]" && pytest` (CI `test` job, Python 3.12). Tests use
  no `conftest.py` and change no `sys.path`, so they import through the
  installed package. There is no linter or formatter. `requires-python` is
  `>=3.10`.
- The repo's CLI conventions are argparse with a short `_DESCRIPTION`
  (`src/testbed_utils/numsummary.py`, `hello.py`), errors as one line on
  stderr, and tests that drive `main()` in-process and assert the exact exit
  code, stdout and stderr (`tests/test_num_summary_cli.py`).
- The layout gate (`.factory/plugins/claims-dev/skills/repo-gate`) requires
  Python under `src/`, tests under `tests/`, and no file over 200 KB.

## Files

New:
- `src/todo/__init__.py`: a docstring and re-exports of the public functions.
- `src/todo/__main__.py`: `from todo.cli import main; raise SystemExit(main())`.
- `src/todo/store.py`: loads and saves the JSON file.
- `src/todo/ops.py`: one function per operation, plus `parse_due` and `TodoError`.
- `src/todo/cli.py`: argparse, output formatting and errors.
- `tests/test_todo_ops.py`, `tests/test_todo_store.py`, `tests/test_todo_cli.py`

Modified:
- `README.md`: a bullet in "What's in here" and a new `## To-do CLI` section.

`pyproject.toml`, CI and `.gitignore` do not change. The tool uses only the
standard library (`argparse`, `json`, `datetime`, `os`, `tempfile`, `re`).

## Design

### Data file (`store.py`)
- The file is always `todo.json` in the current directory. There is no option
  or environment variable to change it.
- Format: a JSON list of items, written UTF-8 with `indent=2`,
  `ensure_ascii=False` and a trailing newline:
  ```json
  [
    {"id": 1, "title": "Buy milk", "done": false, "due": "2026-12-05"},
    {"id": 2, "title": "Call Ada", "done": true, "due": null}
  ]
  ```
- `load(path) -> list[dict]`:
  - A missing file loads as `[]`. Read-only commands do not create it.
  - The file is rejected if it is not valid JSON, is not a list, or contains an
    item that is not an object with an int `id`, a str `title`, a bool `done`
    and a `due` that is a str or null. Each of these raises
    `TodoError("todo.json is not a valid to-do file")`. The item check keeps a
    hand-edited file from crashing the tool with a `KeyError` later.
  - An `OSError` (unreadable file, a directory named `todo.json`) raises
    `TodoError("cannot read todo.json: <reason>")`.
- `save(path, items)`:
  - Writes a temp file in the same directory, then calls `os.replace`, so an
    interrupted write never leaves a half-written file.
  - An `OSError` raises `TodoError("cannot write todo.json: <reason>")`.

### Operations (`ops.py`), pure functions on the item list
- `parse_due(text) -> str`: accepts a strict `YYYY-MM-DD`, checked by the
  regex `^\d{4}-\d{2}-\d{2}$` and then `date.fromisoformat`.
  - A bad format or an impossible date (`2026-02-30`) raises
    `TodoError("invalid due date '<text>': expected YYYY-MM-DD")`.
  - The regex is needed because Python 3.11+ `fromisoformat` also accepts
    forms such as `20261205`. It also gives the same behaviour on 3.10.
  - Past dates are allowed.
- `add_item(items, title, due=None) -> dict`:
  - Strips the title. An empty or whitespace-only title raises
    `TodoError("title must not be empty")`.
  - The new id is `max(id) + 1`, or 1 for an empty list.
  - Appends `{"id", "title", "done": False, "due"}` and returns the item.
- `list_items(items) -> list[dict]`: returns copies of every item, sorted by
  id.
- `mark_done(items, item_id) -> dict`: sets `done=True` and returns the item.
  An item that is already done stays done and the call succeeds. An unknown id
  raises `TodoError("no item with id <n>")`.
- `remove_item(items, item_id) -> dict`: removes the item and returns it. An
  unknown id raises `TodoError`.

### CLI (`cli.py`)
- `main(argv: list[str] | None = None) -> int`. The usage line is
  `python -m todo [--json] {add,list,done,remove} ...`.
- `--json` is one option on the main parser, so it goes before the command:
  `python -m todo --json list`.
- Commands:
  - `add TITLE [--due YYYY-MM-DD]`: TITLE is one argument, so a title with
    spaces is quoted.
  - `list`
  - `done ID`
  - `remove ID`
  - IDs use an argparse `type` that accepts positive ints only.
- `--help`:
  - The main parser has a one-line `_DESCRIPTION` of at most 76 characters,
    following the repo's convention.
  - Its epilog gives an example for each command and names the data file
    (`RawDescriptionHelpFormatter`).
  - Every command has a `help=` text and its own `--help`.
  - The subparsers are `required=True`, so running with no command is a usage
    error.
- Text output:
  - add prints `Added 1: Buy milk (due 2026-12-05)`.
  - done prints `Done 1: Buy milk`, or `Already done 1: Buy milk`.
  - remove prints `Removed 1: Buy milk`.
  - list prints one line per item, `[ ] 1  Buy milk  (due 2026-12-05)`, with
    `[x]` for a done item and no due part when there is no due date. An empty
    list prints `No items.`
- `--json` output is one JSON document on stdout:
  - add, done and remove print the item object.
  - list prints the array of items (`[]` when there are none).
- Errors. Every error exits with code 2 and prints nothing on stdout.
  - argparse usage errors: an unknown command or option, a missing argument, a
    non-integer or non-positive ID, or no command. argparse prints its usage
    and `error:` lines on stderr and exits 2, the same with or without
    `--json`. These errors happen while the arguments are parsed, before the
    tool knows whether `--json` was given.
  - `TodoError`: an empty title, a bad due date, an unknown ID, an invalid
    data file, or a read or write failure.
    - Without `--json`, it prints one line on stderr:
      `todo: error: <message>`.
    - With `--json`, it prints `{"error": "<message>"}` on stderr instead.
- A write command never overwrites an invalid data file. The error stops the
  command before `save` runs.

## Decisions and assumptions (for the MR reviewer)

- **The package is `todo`, at the top level of `src/`** next to `guestbook`, so
  the command is `python -m todo`. No console script is added, because the
  story asks only for `python -m`.
- **The data file is fixed at `./todo.json`.** The story asks only for "a JSON
  file". A configurable path can be added later.
- **Every error the tool reports exits 2**, including read and write failures
  and a corrupt `todo.json`. This follows the story's "bad input → exit 2"
  rule. The file is the tool's input, so the tool uses no second error code.
- **With `--json`, the tool's own errors are JSON too** (`{"error": ...}`) on
  stderr. stdout stays empty on failure, so a script can rely on the exit code
  and read stdout only on success. argparse usage errors stay as argparse's
  text, for the reason given above.
- **"Due dates" means an optional `--due` on `add`, shown by `list` and
  included in JSON output.** The tool has no separate command to set, change or
  clear a due date, and it does not compute whether an item is overdue. The
  story lists due dates next to the four operations but does not ask for a
  separate operation.
- **IDs are `max + 1`.** Removing the item with the highest id lets the next
  `add` reuse that number. No `next_id` counter is stored.
- `done` on an item that is already done succeeds and changes nothing.
- The tool accepts only `YYYY-MM-DD` dates. It does not accept natural-language
  dates such as "tomorrow".
- The temp file plus `os.replace` save is an addition the story does not ask
  for. It costs a few lines and protects the user's list from a torn write.
- Not built, because the story does not ask for them: list filters, overdue
  markers, editing items, undoing `done`, and locking against concurrent
  writers.

## Tests (pytest)

All tests run in `tmp_path` via `monkeypatch.chdir`. Nothing touches the repo
or the home directory.

- `tests/test_todo_ops.py`:
  - `parse_due`:
    - accepts a valid date and the leap day `2028-02-29`;
    - rejects `2026-02-30`, `2026-13-01`, `20261205`, `12/05/2026`, `""` and
      a date with surrounding spaces.
  - `add_item`:
    - the first id is 1, and later ids are sequential;
    - the id is max+1 after an item in the middle is removed;
    - the title is trimmed;
    - empty and whitespace-only titles are rejected;
    - `due` is stored, or `None` when not given;
    - a unicode or Hebrew title is kept.
  - `list_items`:
    - an empty list returns `[]`;
    - items come back sorted by id;
    - it returns copies, so changing the result leaves the data unchanged.
  - `mark_done`: sets the item done; calling it again succeeds and changes
    nothing; an unknown id raises `TodoError`.
  - `remove_item`: removes and returns the item; an unknown id raises
    `TodoError`.
- `tests/test_todo_store.py`:
  - A missing file loads as `[]` and is not created.
  - save followed by load round-trips the items, including unicode.
  - The saved file is valid JSON and ends with a newline.
  - Each of these raises `TodoError`: invalid JSON, a JSON object instead of a
    list, an item missing a key, an item with a wrongly typed field, and a
    directory named `todo.json`.
  - No temp file is left behind after `save`.
- `tests/test_todo_cli.py`: calls `main([...])` in-process with `capsys`. A
  helper catches argparse's `SystemExit` and returns `(code, out, err)`, like
  `run_main` in `tests/test_num_summary_cli.py`.
  - Full flow: add with and without `--due`, then list, done, list, remove.
    Each step checks the exact text and exit code 0.
  - `--json` for each command: stdout parses with `json.loads` and has the
    expected shape.
  - Exit code 2 and empty stdout for each of these:
    - no command;
    - an unknown command;
    - a missing title;
    - an empty title;
    - a bad `--due`;
    - ID `abc`, `0` or `-1`;
    - an unknown ID for `done` and for `remove`;
    - a corrupt `todo.json`, whose contents stay unchanged after `add`;
    - a directory named `todo.json`.
  - Stderr on those failures:
    - a `TodoError` without `--json` prints one line starting `todo: error:`;
    - a `TodoError` with `--json` prints stderr that parses as
      `{"error": ...}`.
  - `list` with no file prints `No items.` and does not create the file.
  - `--help` exits 0, and its output contains `usage:`, the description and an
    example. Each command's `--help` also exits 0.
  - One subprocess test runs `[sys.executable, "-m", "todo", "--help"]` and
    checks for exit code 0, which shows the `python -m` entry point works from
    the installed package.

## README

- Add a `src/todo/` bullet to "What's in here".
- Add a new `## To-do CLI` section after the Guestbook section, covering:
  - how to run the tool (`pip install -e .`, `python -m todo --help`);
  - that items are kept in `./todo.json`;
  - an example for each command with its output, including `--due` and
    `--json`;
  - the exit codes (0 for success, 2 for any error) with an error example.

## Verification

From the repo root `play1-79db628f23`:
1. Run `pip install -q -e ".[test]" && pytest`. The whole suite passes,
   including the three new test modules.
2. Run a manual smoke test in a temporary directory:
   - `python -m todo --help`
   - `python -m todo add "Buy milk" --due 2026-12-05`
   - `python -m todo --json list`
   - `python -m todo done 1`
   - `python -m todo remove 1`
   - `python -m todo add ""; echo $?` prints `2`.
   - `python -m todo add x --due 2026-02-30; echo $?` prints `2`.
3. Run `git diff --stat main...HEAD`. It lists only the new `src/todo/*` files,
   the three test files and `README.md`, which satisfies the layout gate.
4. Check against the security checklist: no new dependencies, no network
   access, and no secrets or real personal data in the tests.

## Departures from the story and readings to note

- `--json` covers results and the tool's own errors. argparse usage errors
  stay as plain text. That is this plan's reading of "`--json` prints the
  result as JSON".
- "Due dates" is read as an optional date on `add`, shown by `list`. There is
  no command to change or clear a due date later.
- Additions the story does not ask for: the atomic save, and the shape checks
  on `todo.json`. Both are small and protect the user's data.
