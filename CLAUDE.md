# testbed-utils

Small Python utilities under `src/testbed_utils`, one module per tool, with its
tests in `tests/test_<module>.py`. Command line tools are registered in
`pyproject.toml` under `[project.scripts]`.

## Setup

Work in a virtualenv: `python -m venv .venv`, activate it, `pip install -e ".[test]"`.
Keep local settings in `.env`.

## Finishing a change

- End every change with a code review and testing: run the `finish-change`
  skill, which reviews the whole diff and runs the full test suite (`pytest`).
  A change is not done without both.
