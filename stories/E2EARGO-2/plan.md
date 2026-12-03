# E2EARGO-2 — Unit converter command-line tool

## Context

Story E2EARGO-2 asks for a terminal unit converter covering length, mass,
temperature and volume, with a separate conversion table module. Acceptance
criteria:

1. A Python package with a `python -m` entry point and clear `--help`.
2. Every operation is its own function with pytest unit tests, edge cases included.
3. Bad input gives a clear error and exit code 2.
4. `--json` prints the result as JSON.
5. The README documents the tool, with examples.

What the repo already gives us (play1, branch `halo/feat/e2eargo-2-20261203-130945`, target `main`):

- setuptools `src/` layout. `[tool.setuptools.packages.find] where = ["src"]`
  picks up any new package under `src/` with no pyproject change, the way
  `src/guestbook/` sits next to `src/testbed_utils/`.
- `.factory/testing.md`: the only gate is `pip install -e ".[test]" && pytest`
  (CI job `test`, Python 3.12, `requires-python >=3.10`). No linter or formatter
  is configured. Tests import through the installed distribution (no conftest
  and no `sys.path` changes), so new tests must do the same.
- The CLI patterns to follow: `src/testbed_utils/numsummary.py` (argparse, small
  pure helpers, `Error: ...` on stderr) and `src/testbed_utils/play1_cli.py`
  (exit code 2 on usage errors). Tests to model: `tests/test_num_summary_cli.py`
  and `tests/test_play1_cli.py`.
- Repo gate skill (`.factory/plugins/claims-dev/skills/repo-gate`): Python source
  goes under `src/`, tests under `tests/`, and no file may exceed 200 KB. This plan
  keeps all three rules.

## Files

New:
1. `src/unitconv/__init__.py`: the package docstring and the public exports
2. `src/unitconv/table.py`: the conversion table module (data plus lookups)
3. `src/unitconv/convert.py`: one function per operation
4. `src/unitconv/cli.py`: argument parsing, output and `main(argv=None) -> int`
5. `src/unitconv/__main__.py`: `raise SystemExit(main())`
6. `tests/test_unitconv_table.py`
7. `tests/test_unitconv_convert.py`
8. `tests/test_unitconv_cli.py`

Modified:
9. `README.md`: a new `## Unit converter` section, plus one bullet under
   "What's in here".

No change to `pyproject.toml`, CI or `src/testbed_utils/`. The package needs only
the standard library.

## 1. `table.py`: the conversion table

Linear categories map each unit symbol to its factor to the category's base unit.
The factors are exact and use international and US customary definitions.

```python
LENGTH = {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
          "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344}          # base: m
MASS   = {"mg": 1e-6, "g": 0.001, "kg": 1.0, "t": 1000.0,
          "oz": 0.028349523125, "lb": 0.45359237}                           # base: kg
VOLUME = {"ml": 0.001, "l": 1.0, "m3": 1000.0,
          "tsp": 0.00492892159375, "tbsp": 0.01478676478125,
          "floz": 0.0295735295625, "cup": 0.2365882365,
          "pt": 0.473176473, "qt": 0.946352946, "gal": 3.785411784}        # base: l (US customary)
TEMPERATURE_UNITS = ("c", "f", "k")
CATEGORIES = {"length": LENGTH, "mass": MASS, "volume": VOLUME, "temperature": TEMPERATURE_UNITS}
```

Functions, each tested separately:
- `normalize_unit(unit: str) -> str`: strips whitespace and lowercases. Raises
  `ConversionError("empty unit")` when the result is empty.
- `category_of(unit: str) -> str`: returns the category of a normalized unit.
  Raises `UnknownUnitError` with the message `unknown unit 'xyz'`.
- `factor(unit: str) -> float`: returns the factor to the base unit for linear
  units. Raises a plain `ValueError` for a temperature unit. Only a programming
  error can trigger that, so the CLI does not treat it as bad input.
- `units_by_category() -> dict[str, tuple[str, ...]]`: used by `--help` and by
  the README.

Error types live in `table.py`: `ConversionError(ValueError)` as the base, with
`UnknownUnitError` and `IncompatibleUnitsError` as subclasses. Every check on
user input raises a `ConversionError`. The CLI catches **only**
`ConversionError` and maps it to exit code 2, so any other exception is a
defect: it shows a traceback and is never reported as bad input.

## 2. `convert.py`: one function per operation

- `parse_value(text: str) -> float`: accepts ints, decimals and scientific
  notation (`"1e3"`, `"-40"`). Rejects empty input, non-numbers, `nan` and
  `inf` with a `ConversionError` such as `invalid number 'abc'`. The
  `ValueError` that `float()` raises is caught and re-raised as
  `ConversionError`.
- `convert_length(value, from_unit, to_unit) -> float`, `convert_mass(...)`,
  `convert_volume(...)`: these share a private `_convert_linear(category, ...)`
  that computes `value * factor(from) / factor(to)`. Each public function checks
  that both units belong to its own category (`IncompatibleUnitsError`). Any
  finite value is accepted, **negatives included**, because differences and
  offsets are legitimate input.
- `convert_temperature(value, from_unit, to_unit) -> float`: converts through
  kelvin (`c→k: v+273.15`, `f→k: (v-32)*5/9+273.15`, and the reverse). Raises
  `ConversionError("temperature below absolute zero")` when the input in kelvin
  is below 0 (see Decisions).
- `convert(value, from_unit, to_unit) -> tuple[str, float]`: the generic entry
  point the CLI uses. It normalizes both units, finds their categories, raises
  `IncompatibleUnitsError("cannot convert length 'km' to mass 'kg'")` when they
  differ, and otherwise dispatches to the category function. It returns
  `(category, result + 0.0)`. The `+ 0.0` turns `-0.0` into `0.0`
  (`-0.0 + 0.0 == 0.0`, sign positive), and `-0.0` can come from input `-0`.
  Rounding would not fix this, because `float(f"{-0.0:.12g}")` is still
  `-0.0`, as I checked.
- `format_number(x: float) -> str`: used **for the text output only**. It
  formats with 12 significant digits (`f"{x:.12g}"`), so float noise such as
  `0.30000000000000004` prints as `0.3` and `212.0` prints as `212`.

## 3. `cli.py` and `__main__.py`

`build_parser()` builds an `argparse.ArgumentParser(prog="python -m unitconv", ...)`
with:
- positionals `value`, `from_unit` and `to_unit`, each with help text. `value`
  is a `str` and is parsed by `parse_value`, so the error text and exit code
  are under our control.
- `--json` (`store_true`): "print the result as a JSON object"
- a description line, and an epilog (`RawDescriptionHelpFormatter`) that lists
  the supported units by category (from `units_by_category()`) and gives three
  examples: `python -m unitconv 5 km mi`, `python -m unitconv -40 c f` and
  `python -m unitconv 2 cup ml --json`.

`main(argv: list[str] | None = None) -> int`:
- Calls `parse_args(argv)`. argparse already exits with code 2 and a usage
  message for missing or extra arguments and unknown options. Negative values
  work without `--`: I ran argparse with `['-40','c','f','--json']` and it
  parsed `-40` as the value. This holds only while no option string looks like
  a negative number, so a CLI test covers both forms (with and without `--`)
  to guard it.
- On `ConversionError` (and nothing else), writes
  `python -m unitconv: error: <message>` to stderr, writes nothing to stdout
  and returns 2. This follows argparse's own error format, so every bad input
  reads the same way.
- On success, prints `5 km = 3.10685596119 mi` as text, with both numbers
  through `format_number`. With `--json` it prints one line,
  `json.dumps({"value": 5.0, "from": "km", "to": "mi", "category": "length", "result": <float from convert>})`,
  and returns 0. The JSON `result` is **not rounded**: it is exactly the float
  `convert` returns. The units in the output are the normalized lowercase symbols.

`__main__.py`: `from unitconv.cli import main; raise SystemExit(main())`.

## 4. Tests (pytest, under `tests/`, importing `unitconv` through the installed package)

- `test_unitconv_table.py`: every unit maps to exactly one category, all
  factors are positive, the base unit's factor is 1, `normalize_unit`
  (`" KM "` becomes `km`, and empty input raises `ConversionError`),
  `category_of` raises `UnknownUnitError`, `factor` raises `ValueError` for a
  temperature unit, and `units_by_category` returns the expected keys.
- `test_unitconv_convert.py`:
  - known values (`pytest.approx`): 1 km = 1000 m, 1 mi = 1.609344 km,
    12 in = 1 ft, 1 lb = 453.59237 g, 16 oz = 1 lb, 1 gal = 3.785411784 l,
    3 tsp = 1 tbsp, 1 m3 = 1000 l.
  - edge cases: an identity conversion, zero, very large and very small values,
    a round trip (A to B to A), negative values accepted (`-1 km` gives
    `-1000 m`, plus negative mass and volume), cross-category units rejected in
    each category function and in `convert`, unit case insensitivity, and
    `convert(-0.0, "m", "cm")` returning a result `r` with `r == 0.0` and
    `math.copysign(1, r) == 1`.
  - temperature: 0 C = 32 F, 100 C = 212 F, -40 C = -40 F, 0 K = -273.15 C,
    absolute zero accepted, anything below it rejected in each unit, and
    C → C identity.
  - `parse_value`: `"1e3"`, `"-2.5"`, `" 7 "`, and `ConversionError` for `""`,
    `"abc"`, `"nan"`, `"inf"`, `"1,5"`.
  - `format_number`: `0.1+0.2` prints as `"0.3"`, `212.0` as `"212"` and
    `3.5` as `"3.5"`.
- `test_unitconv_cli.py`: calls `main([...])` with `capsys` and checks:
  - text output, including a negative length (exit code 0).
  - `--json` output parsed with `json.loads`, checking the exact keys. For
    `0.1 m cm --json`, `result` equals `convert(0.1, "m", "cm")[1]` exactly
    (no rounding).
  - a negative temperature both with and without `--`.
  - exit code 2 with an error on stderr and an empty stdout for an unknown unit,
    incompatible units, a non-numeric value, nan, a value below absolute zero,
    a missing argument and an unknown option. argparse cases run under
    `pytest.raises(SystemExit)` and assert `.code == 2`.
  - `--help` exits 0 and mentions every category and `--json`.
  - one subprocess test, `[sys.executable, "-m", "unitconv", "1", "km", "m"]`,
    which shows the real `python -m` entry point works and returns 0, and a
    second one for a bad unit that returns 2.

## 5. README

Adds a `## Unit converter` section after the Guestbook section. It covers the
install (`pip install -e .`), usage (`python -m unitconv VALUE FROM TO [--json]`),
a table of units by category, and examples with their real output: text, a
negative temperature, `--json`, and one error with exit code 2. It also states
the rules: symbols are case-insensitive, volumes are US customary, the text
output shows 12 significant digits while the JSON `result` is unrounded,
negative values are accepted, and temperatures below absolute zero are
rejected. The examples are pasted from a real run during the build.

## Decisions and assumptions (for the MR reviewer)

- **The new top-level package `unitconv`** sits next to `guestbook`, not inside
  `testbed_utils`, because the story asks for "a Python package" with its own
  `python -m` entry point. No console script is added to `pyproject.toml`: the
  story asks only for `python -m`, and leaving it out keeps the diff smaller. It
  is easy to add later.
- **Units are symbols only** and case-insensitive; there are no long-name
  aliases such as "meters". Volume uses US customary measures (`gal`, `qt`,
  `pt`, `cup`, `floz`, `tsp`, `tbsp`), and the README says so. Imperial gallons
  are not included.
- **Negative values are accepted** in every category, because the story does
  not call them bad input.
- **Departure from the story's wording: a temperature below absolute zero
  (0 K) is bad input** (exit code 2). The story does not name it, but such a
  value has no physical meaning. The offset formulas only apply to absolute
  temperatures, so the "deltas" argument for negatives does not apply here.
  Undoing it means deleting one check and its tests.
- **Errors are always plain text on stderr**, even with `--json`. stdout stays
  empty on error and the exit code is 2. JSON error output is not part of the
  story.
- **Only the text output is rounded** (12 significant digits, to hide float
  noise). The `--json` `result` is the exact float the conversion returns,
  with `-0.0` normalized to `0.0`.
- **Only `ConversionError` maps to exit code 2.** A stray `ValueError` from a
  bug shows up as a traceback, not as "bad input".
- The story names "operations" without listing them. This plan reads them as
  the four category conversions, the generic `convert`, value parsing, unit
  normalization and lookup, and text formatting. Each is its own tested
  function.
- **Repository facts checked before planning:**
  - `pyproject.toml` has `[tool.setuptools.packages.find] where = ["src"]`.
    That is how `src/guestbook/` already ships next to `testbed_utils` with no
    per-package entry, so `unitconv` is installed by `pip install -e ".[test]"`
    with no pyproject change.
  - `tests/` has no `conftest.py` and no `sys.path` changes.
  - `.factory/testing.md` declares `pytest` after `pip install -e ".[test]"` as
    the single gate, with no linter or formatter.
  - The repo-gate rules (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`)
    are source under `src/`, tests under `tests/`, and no file over 200 KB.

## Verification

```bash
cd /workspace/play1-79db628f23
pip install -q -e ".[test]" && pytest            # the repository's full gate
python -m unitconv --help
python -m unitconv 5 km mi; echo $?               # 0
python -m unitconv -3 km m; echo $?               # -3 km = -3000 m, 0
python -m unitconv -40 c f --json; echo $?        # {"value": -40.0, ... "result": -40.0}, 0
python -m unitconv -300 c k; echo $?              # below absolute zero on stderr, 2
python -m unitconv 1 km kg; echo $?               # error on stderr, 2
python -m unitconv abc m ft; echo $?              # error on stderr, 2
```

Before finishing, also confirm that `git status` shows only the files listed
above, and that the README examples match the real output.
