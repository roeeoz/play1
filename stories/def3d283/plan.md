# Plan — e2e-roam-operator A: add a `title_words` helper

## Context
The story asks for a new helper `title_words(text)` in a new module
`src/testbed_utils/titlewords.py`. It returns the text with the first letter of
every whitespace-separated word in upper case. It also asks for one small test in
a new file `tests/test_titlewords.py`, and says "Nothing else".

What I checked in the repo (`roeeoz/play1`, branch at `c032df9`):
- **Module style.** `src/testbed_utils/textutils.py` opens with a module docstring
  and `from __future__ import annotations`. Its functions have type hints and
  docstrings with `>>>` examples, for example `slugify` and `truncate`.
- **Test style.** Tests import from the installed package, for example
  `from testbed_utils.textutils import ...` in `tests/test_textutils.py`. There is
  no `conftest.py`.
- **Test gate.** `.factory/testing.md` names `pip install -q -e ".[test]" && pytest`.
  `pyproject.toml` sets `[tool.pytest.ini_options] testpaths = ["tests"]` and
  `addopts = "-q"`, and there is no `--doctest-modules`. So docstring examples are
  documentation only and are not part of the gate.

## Changes (exactly two new files, nothing else)

### 1. `src/testbed_utils/titlewords.py` (new)
- Module docstring, `from __future__ import annotations`, `import re`.
- A module-level `_WORD_RE = re.compile(r"\S+")`.
- A private helper `_cap_first_letter(word: str) -> str`. It finds the first
  character in `word` for which `ch.isalpha()` is true, upper-cases that one
  character, and returns the word with everything else unchanged. If the word
  contains no letter, it returns the word as is.
- `def title_words(text: str) -> str:` returns
  `_WORD_RE.sub(lambda m: _cap_first_letter(m.group(0)), text)`.
- A docstring that states the rules below, with one `>>>` example in the style of
  `textutils.py`: `title_words("hello (big)  2nd world")` → `'Hello (Big)  2Nd World'`.

Rules (written in the docstring):
- **The first letter is the first alphabetic character of the word, not its first
  character.** This is how the plan reads the story's "first letter". So
  `"(hello"` → `"(Hello"`, `"'tis"` → `"'Tis"`, and `"2nd"` → `"2Nd"`.
  A word with no letters, such as `"42"` or `"--"`, is left unchanged.
- **Only that one letter changes.** All other characters keep their case, so
  `"mcDonald"` → `"McDonald"`. This is unlike `str.title()`, which lower-cases the
  rest of each word and also starts a new word after an apostrophe.
- **Whitespace is kept exactly as written.** That covers runs of spaces, tabs,
  newlines, and whitespace at the start or end. `""` returns `""`.

### 2. `tests/test_titlewords.py` (new)
One small test function, importing `from testbed_utils.titlewords import title_words`:
- `assert title_words("hello (big)  2nd world") == "Hello (Big)  2Nd World"`.

This one assertion covers three things: plain words are capitalised, the first
letter is found after a leading non-letter (`(big)`, `2nd`), and a double space is
kept.

### Deliberately not changed
The story says "Nothing else", so these stay unchanged: `src/testbed_utils/__init__.py`
(its `__all__` and re-exports), `README.md` and `pyproject.toml`. The function is
imported from `testbed_utils.titlewords`.

## Verification
From `/workspace/play1-79db628f23`:
```
pip install -q -e ".[test]" && pytest
```
Expected: the whole suite passes, including `tests/test_titlewords.py`.
Also run `python -m doctest src/testbed_utils/titlewords.py` so that the docstring
example is known to be correct, even though the gate does not run it.
