# E2EARGO-3 — implementation log

## What was built

A to-do list CLI, `python -m todo`, as the new package `src/todo/`, built as
the approved plan describes:

- `src/todo/ops.py`: one function per operation (`add_item`, `list_items`,
  `mark_done`, `remove_item`) plus `parse_due` and `TodoError`.
- `src/todo/store.py`: `load` / `save` of `./todo.json` (atomic save via a temp
  file and `os.replace`; shape checks on every item).
- `src/todo/cli.py`: argparse (`--json` before the command; `add`, `list`,
  `done`, `remove`), text and JSON output, every error exits 2.
- `src/todo/__main__.py`, `src/todo/__init__.py`.
- Tests: `tests/test_todo_ops.py`, `tests/test_todo_store.py`,
  `tests/test_todo_cli.py` (in-process `main()` with `capsys`, plus one
  subprocess run of `python -m todo --help`). All run in `tmp_path`.
- `README.md`: a bullet under "What's in here" and a `## To-do CLI` section
  with examples, the data-file format and exit codes.

`pyproject.toml`, CI and `.gitignore` are unchanged; only the standard library
is used.

## Small choices within the plan

- `add_item` validates `due` itself through `parse_due` (the plan had the CLI
  pass a raw string), so the function rejects a bad date even when called
  directly.
- `load` also reports a file that is not valid UTF-8 as
  `cannot read todo.json: ...` instead of crashing.
- An `id` of `true` in the file is rejected (bool is an int subclass in Python).
- `parse_due` also has a test for a non-leap `2027-02-29`.

No departures from the plan or the story.

## What was run

- `pip install -q -e ".[test]" && pytest` in the turn's virtualenv
  (Python 3.12.15, the same minor version as CI): 247 passed, including the three new modules.
- Manual smoke run in an empty temp directory: `--help`, `add --help`,
  `add "Buy milk" --due 2026-12-05`, `add "Call Ada"`, `list`, `done 1` twice
  (`Done` then `Already done`), `--json list`, `remove 2`, and the file's
  contents; `add ""`, `add x --due 2026-02-30`, `--json done 9`, `done abc`
  and no command each exited 2 with the expected stderr. The README examples
  are copied from that run.

## Not verified here

- Python 3.10 and 3.11 (`requires-python >= 3.10`) were not run; CI at the
  merge request's head is the record.
