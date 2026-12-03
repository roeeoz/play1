# E2EARGO-1 — `textstats`: text statistics command-line tool

## Context

Story E2EARGO-1: a writer wants a small CLI that reports statistics and
readability scores for a text file. It adds a new Python package `textstats`,
run as `python -m textstats <file>` (with `--json`), plus pytest tests and
README documentation.

Repo facts this plan relies on (each read in the checkout at `8f4843b`):
- `pyproject.toml` has `[tool.setuptools.packages.find] where = ["src"]` and
  already ships two packages found that way (`src/testbed_utils/`,
  `src/guestbook/`), so a new `src/textstats/` is installed by
  `pip install -e .` with **no pyproject.toml change**. The build confirms this
  by running `python -m textstats` after the editable install, and the
  subprocess test below fails if it stops being true.
- `.factory/testing.md` says: "There is no linter, formatter, type checker or
  coverage tool configured anywhere in this repository, so install + `pytest`
  is the complete pre-merge check". `.github/workflows/ci.yml` has exactly two
  jobs: `test` (`pip install -e ".[test]"`, then `pytest`, Python 3.12) and
  `gate` (fails only if a root `CI_FAIL` file exists).
- No `conftest.py` exists anywhere and no file under `tests/` or `src/`
  touches `sys.path`, so tests import through the installed package. The new
  tests keep it so.
- `.factory/plugins/claims-dev/skills/repo-gate`: Python source under `src/`,
  tests under `tests/`, no file > 200 KB.
- Existing CLI style to follow: `src/testbed_utils/numsummary.py` (argparse,
  `Error: ...` on stderr, `sys.exit`), tests in `tests/test_num_summary_cli.py`.
- Standard library only — **no new dependencies** (stop-word list is embedded).

## Files

New:
1. `src/textstats/__init__.py` — package docstring only (no re-exports, no code).
2. `src/textstats/__main__.py` — `from textstats.cli import main` / `raise SystemExit(main())`.
3. `src/textstats/stopwords.py` — `ENGLISH_STOP_WORDS: frozenset[str]`.
4. `src/textstats/analysis.py` — tokenising and counting.
5. `src/textstats/readability.py` — the four scores, one function each.
6. `src/textstats/cli.py` — reading the file, building/formatting the report, `main`.
7. `tests/test_textstats_analysis.py`, `tests/test_textstats_readability.py`,
   `tests/test_textstats_cli.py`.

Modified:
8. `README.md` — new "textstats" section + one bullet in "What's in here".

Nothing else (no CI, no pyproject, no console-script entry — the story asks
only for `python -m textstats`).

## Module design

### `analysis.py` (all pure functions)

- `WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")` — a word is a run of
  letters (any Unicode letter), with internal apostrophes allowed
  (`don't`, `writer’s`). Digits and `_` are not words; hyphens split
  (`well-known` → 2 words).
- `tokenize_words(text) -> list[str]` — `WORD_RE.findall`, with `’` normalised
  to `'`. Case preserved.
- `split_sentences(text) -> list[str]` — `re.split(r"[.!?]+", text)`, keep only
  segments containing at least one word (stripped). Text with words but no
  terminal punctuation → 1 sentence. `"3.14 is pi."` → 1 sentence (segment
  `"3"` has no word).
- `word_count(text) -> int`, `sentence_count(text) -> int`.
- `average_sentence_length(words: int, sentences: int) -> float` — `words /
  sentences`; `ValueError` if `sentences <= 0`.
- `count_syllables(word) -> int` — English heuristic, deterministic:
  1. NFKD-normalise, drop non-ASCII, lowercase, keep `a–z` only.
  2. `n` = number of `[aeiouy]+` groups.
  3. If the word ends in `e`, `n > 1`, and it does **not** end in consonant+`le`,
     `n -= 1` (silent e).
  4. Return `max(n, 1)` (every word has ≥ 1 syllable).
  Expected: `the`→1, `make`→1, `fire`→1, `cat`→1, `table`→2, `syllable`→3,
  `readability`→5, `rhythm`→1, `"I"`→1.
- `polysyllable_count(words: list[str]) -> int` — words with ≥ 3 syllables
  (used as Gunning fog "complex words" and SMOG "polysyllables").
- `total_syllables(words) -> int` — sum of `count_syllables`.
- `top_words(words) -> list[tuple[str, int]]` — lowercase each word, drop
  words in `ENGLISH_STOP_WORDS`, count, sort by `(-count, word)` (alphabetical
  tie-break so output is deterministic), first 10 (module constant
  `TOP_WORDS = 10`; no parameters for the count or the list).

### `readability.py` (pure functions of counts)

Validation: the three functions that take `words` raise `ValueError` when
`words <= 0` or `sentences <= 0`; `smog_index` takes no `words` and raises
`ValueError` only when `sentences <= 0`.

- `flesch_reading_ease(words, sentences, syllables)` =
  `206.835 − 1.015·(words/sentences) − 84.6·(syllables/words)`
- `flesch_kincaid_grade(words, sentences, syllables)` =
  `0.39·(words/sentences) + 11.8·(syllables/words) − 15.59`
- `gunning_fog(words, sentences, complex_words)` =
  `0.4·((words/sentences) + 100·(complex_words/words))`
- `smog_index(sentences, polysyllables)` =
  `1.0430·√(polysyllables·30/sentences) + 3.1291`

Return unrounded floats; rounding happens only in the report.

### `stopwords.py`

A hand-written frozenset of common English function words (no third-party
list copied, no dependency): articles, pronouns and their forms, auxiliaries,
prepositions, conjunctions, determiners, common contractions. Start from:

```
a about above after again against all am an and any are aren't as at be
because been before being below between both but by can can't cannot could
couldn't did didn't do does doesn't doing don't down during each few for from
further had hadn't has hasn't have haven't having he he'd he'll he's her here
here's hers herself him himself his how how's i i'd i'll i'm i've if in into
is isn't it it's its itself let's me more most mustn't my myself no nor not of
off on once only or other ought our ours ourselves out over own same shan't
she she'd she'll she's should shouldn't so some such than that that's the their
theirs them themselves then there there's these they they'd they'll they're
they've this those through to too under until up very was wasn't we we'd we'll
we're we've were weren't what what's when when's where where's which while who
who's whom why why's will with won't would wouldn't you you'd you'll you're
you've your yours yourself yourselves
```

All lowercase, `'` apostrophes (tokens are normalised to `'` before lookup).

### `cli.py`

- `read_text(path) -> str` — `Path(path).read_text(encoding="utf-8")`;
  `OSError` / `UnicodeDecodeError` → raises `TextStatsError(f"cannot read '{path}': {reason}")`
  (`reason` = `exc.strerror` or `"not valid UTF-8 text"`). If `text.strip() == ""`
  → `TextStatsError(f"'{path}' is empty")`.
- `class TextStatsError(Exception)` — the only error the CLI catches.
- `build_report(text) -> dict` — tokenises once and returns:
  ```json
  {
    "word_count": 42,
    "sentence_count": 3,
    "average_sentence_length": 14.0,
    "top_words": [{"word": "draft", "count": 3}, ...],
    "readability": {
      "flesch_reading_ease": 65.73,
      "flesch_kincaid_grade": 7.12,
      "gunning_fog": 9.4,
      "smog_index": 8.9
    }
  }
  ```
  Floats rounded with `round(x, 2)`. If the text has no words (e.g. only
  digits/punctuation) → `TextStatsError("'<path>' contains no words")` (raised
  from `main`, since `build_report` doesn't know the path: `build_report`
  raises `TextStatsError("text contains no words")`, `main` prefixes the path).
- `format_text(report) -> str` — human-readable, numbers with 2 decimals:
  ```
  Words: 42
  Sentences: 3
  Average sentence length: 14.00 words
  Flesch reading ease: 65.73
  Flesch-Kincaid grade: 7.12
  Gunning fog index: 9.40
  SMOG index: 8.90
  Most common words:
    1. draft (3)
    2. ...
  ```
  When every word is a stop word: `Most common words: (none)`.
- `main(argv=None) -> int` — argparse `prog="textstats"`, positional `file`,
  `--json` flag. On success prints `format_text(report)` or
  `json.dumps(report, indent=2, ensure_ascii=False)` to stdout, returns 0.
  On `TextStatsError` prints one line `textstats: error: <message>` to stderr,
  nothing to stdout, returns **2**. (argparse usage errors also exit 2 with the
  same `textstats: error:` prefix — consistent.)

## Tests (pytest, in `tests/`, importing `textstats.*`)

Every function in the package gets direct tests, private helpers included:
if the build adds any helper not listed here (e.g. a `_`-prefixed formatter),
it also adds a test for it.

- `test_textstats_analysis.py`: `tokenize_words` (apostrophes incl. `’`,
  hyphen split, digits excluded, Unicode letters), `split_sentences`
  (`.`/`!`/`?`, `...`, no final punctuation, numbers like `3.14`, empty text),
  `word_count`, `sentence_count`, `average_sentence_length` (value + `ValueError`
  on 0), `count_syllables` (the table above, parametrised), `total_syllables`,
  `polysyllable_count`, `top_words` (case-insensitivity, stop words removed,
  tie-break alphabetical, limit 10 with >10 candidates, empty
  result), and a sanity test that `ENGLISH_STOP_WORDS` is lowercase and
  contains `the`/`and`.
- `test_textstats_readability.py`: hand-computed values with `pytest.approx`:
  - `flesch_reading_ease(100, 5, 150)` → 59.635
  - `flesch_kincaid_grade(100, 5, 150)` → 9.91
  - `gunning_fog(100, 5, 10)` → 12.0
  - `smog_index(30, 30)` → 8.841846…
  - `ValueError` for zero sentences in all four functions, and for zero words
    in `flesch_reading_ease`, `flesch_kincaid_grade` and `gunning_fog`
    (`smog_index` has no words argument).
- `test_textstats_cli.py`:
  - `read_text`: normal file, missing file, directory,
    non-UTF-8 bytes, empty file, whitespace-only file (all via `tmp_path`).
  - `build_report`: exact dict for a short fixed text; no-words text raises.
  - `format_text`: exact string for a fixed report; `(none)` case.
  - `main([...])` with `capsys`: text output exact; `--json` output parses
    with `json.loads` and equals `build_report(text)`; missing file / empty
    file / non-UTF-8 / digits-only file → return 2, stdout empty, one stderr
    line starting `textstats: error:`.
  - One subprocess test: `[sys.executable, "-m", "textstats", path]` returns 0
    and prints `Words:`; with an empty file returns 2 — proves the `-m` entry
    point (`__main__.py`).

## README

Add a short "textstats — text statistics" section (after "Guestbook API"):
one paragraph on what it reports, usage (`python -m textstats <file>`,
`--json`), one example — a short input and its **real output**, generated by
running the tool, not hand-written — and the `--json` form of the same
example, plus one sentence that an empty, unreadable or wordless file exits 2.
No formulas or limitations section (those stay in the plan and code
docstrings). Add a bullet for `src/textstats/` under "What's in here".

## Decisions and assumptions (for the MR reviewer)

- **Heuristic NLP, English only, stdlib only.** Syllables are a vowel-group
  heuristic, so scores approximate published calculators. Sentences split on
  `.`/`!`/`?`, so abbreviations (`e.g.`, `Dr.`) inflate the sentence count.
  Noted in the module docstrings.
- **Gunning fog "complex words" = words with ≥ 3 syllables**, without the
  classic exclusions (proper nouns, compounds, `-es/-ed/-ing` suffixes).
- **SMOG is computed for any length**, though the formula is calibrated for
  ≥ 30 sentences (noted in its docstring).
- **Departure from the story — what counts as "empty":** the story names
  only empty files. The plan also gives exit 2 with a clear error for
  whitespace-only files and files with no words (only digits/punctuation),
  because every formula divides by the word count, so some error path is
  needed, and treating it like an empty file is the smallest, most consistent
  one. Easy to change: one message and one branch in `main`.
- **Unreadable** = missing, directory, permission denied, or not UTF-8.
  No special BOM handling: a leading BOM is not a letter, so the tokenizer
  already ignores it. No restriction to the current directory (unlike
  `numsummary`, whose story required one).
- **Numbers rounded to 2 decimals** in both text and JSON output.
- **Top-words ties broken alphabetically**; fewer than 10 listed when fewer
  distinct non-stop words exist.
- **Average sentence length is in words per sentence.**
- **No console script** is added to `pyproject.toml`; only `python -m textstats`
  as the story asks.
- Existing `testbed_utils.textutils.word_count` is not reused. Its body is
  `return len(text.split())` (`src/testbed_utils/textutils.py:52`), so it
  counts `"--"` or `"42"` as words, while the syllable and readability counts
  need the letter-based tokens; using it would make word count and formulas
  disagree.

## Verification

From `/workspace/play1-79db628f23`:
1. `pip install -q -e ".[test]" && pytest` — full suite green (new and existing).
2. Manual: write a sample paragraph to a temp file; run
   `python -m textstats sample.txt` and `python -m textstats --json sample.txt`;
   `python -m textstats /nonexistent; echo $?` → `2`; same for an empty file.
3. Paste the real sample output into README; re-run to confirm it matches.
4. `git status` shows only the files listed above.
