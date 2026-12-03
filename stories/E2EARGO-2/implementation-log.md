# E2EARGO-2 — implementation log

## What was built

A new standard-library package `src/unitconv/`, run as `python -m unitconv VALUE FROM TO [--json]`,
built as the plan describes:

- `table.py` — the conversion table (length, mass, US-customary volume, temperature units), the error
  types (`ConversionError` → `UnknownUnitError`, `IncompatibleUnitsError`) and the lookups
  `normalize_unit`, `category_of`, `factor`, `units_by_category`.
- `convert.py` — `parse_value`, `convert_length`, `convert_mass`, `convert_volume`,
  `convert_temperature`, the generic `convert`, and `format_number` (text output only).
- `cli.py` / `__main__.py` — argparse CLI; `--help` lists the units by category and gives examples;
  `--json` prints `{"value", "from", "to", "category", "result"}` with an unrounded `result`; any
  `ConversionError` prints `python -m unitconv: error: <message>` on stderr, nothing on stdout, and
  exits 2 (argparse usage errors exit 2 on their own).
- Tests: `tests/test_unitconv_table.py`, `tests/test_unitconv_convert.py`, `tests/test_unitconv_cli.py`
  (including two subprocess runs of the real `python -m unitconv` entry point).
- `README.md` — a "What's in here" bullet and a `## Unit converter` section (install, usage, units
  table, examples pasted from a real run, rules).

No change to `pyproject.toml`, CI or existing packages.

## Departures from / additions to the plan

- **Absolute zero in °F has a float tolerance.** `-459.67 f` computes to a few ulps below 0 K, so a
  strict `< 0` check would have rejected absolute zero itself in Fahrenheit. The check is
  `kelvin < -1e-9`, and the kelvin value is clamped to 0 before converting out. Tested for c, f and k.
- **Negative values in scientific notation need `--`.** argparse (3.10–3.12) reads `-1e3` as an option,
  because its negative-number pattern only covers `-5` and `-.5`; `python -m unitconv -1e3 m km`
  then exits 2 with a usage error. The plan's claim that negatives work without `--` holds for
  `-40` and `-2.5` (tested), not for `-1e3`. Rather than patch argparse internals, the `--help` epilog
  and the README say to put `--` first, and a test covers `-- -1e3 m km`.
- The identity check in `convert_temperature` still validates the input, so `-300 c c` is rejected
  too.
- `parse_value` also rejects values that overflow to infinity (`1e400`). It accepts what `float()`
  accepts, which includes `1_000` (underscored digits): left as is.

## What was run

- `pip install -q -e ".[test]" && pytest` in the turn's virtualenv (Python 3.12.15): **280 passed**.
- By hand: `--help`; `5 km mi` → `5 km = 3.10685596119 mi`, exit 0; `-3 km m` → `-3 km = -3000 m`;
  `-40 c f --json` → `{"value": -40.0, "from": "c", "to": "f", "category": "temperature", "result": -40.0}`;
  `-- -40 C F` → `-40 c = -40 f`; `-300 c k`, `1 km kg`, `abc m ft`, `nan m ft`, `1 xx m` → error on
  stderr, exit 2; missing arguments → argparse usage error, exit 2. The README examples are copied
  from these runs.

## Not verified here

- Only Python 3.12 was run; `requires-python` is `>=3.10`. The code uses `dict[...]`/`list[...] | None`
  annotations, which are fine on 3.10.

## Resumed turn (after the earlier attempt ended before its result was reported)

Both commits of the earlier attempt were intact (`4296b0d` code, tests and README; `0dbdf82` this log) and
the tree was clean. No code change was needed. Re-ran in a fresh virtualenv: `pip install -e ".[test]" && pytest`
→ 280 passed; `python -m unitconv 5 km mi` → exit 0; `1 km kg` → error, exit 2; `-40 c f --json` → JSON as documented.
