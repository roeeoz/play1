# ECO-1 — e2e: count the words of a text

## Context
The story asks for a new module `src/testbed_utils/wordstats.py` with one function,
`word_counts(text: str) -> dict[str, int]`, giving how often each word occurs in a text.
Comparison ignores case, punctuation around a word is dropped, an apostrophe inside a
word is kept (`don't`), the result is ordered by frequency (descending) and then
alphabetically, and an empty text gives `{}`.

Target repo: `roeeoz/play1`, branch `halo/feat/eco-1-20261225-082903`, merging into
`e2e-check-order`.

**Dependencies:** the story is on the built-in tracker, and its title and description are the
whole ticket. They name no linked artifacts and no blockers, so this plan has no
*Unfinished dependencies* section and the MR Summary does not open with
*Started ahead of its dependencies*.

## The change (roeeoz/play1)

1. **Create `src/testbed_utils/wordstats.py`.** It has a module docstring,
   `from __future__ import annotations`, module-level compiled regex, and `word_counts`:
   - Lower-case the text (`str.lower()`, as the rest of the package does).
   - Find words with `re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)`. A word is a run of letters
     and digits, and single ASCII apostrophes may join parts of one word. Apostrophes, quotes
     and other punctuation at either end of a word are not part of it.
   - Count with `collections.Counter`. Build the result as
     `dict(sorted(counts.items(), key=lambda kv: (-kv[1], _alpha_key(kv[0]), kv[0])))`. This is a
     plain `dict`, and its insertion order carries the required ordering.
   - `_alpha_key(word)` is a private helper. It applies `unicodedata.normalize("NFKD", word)`
     and drops combining marks (`unicodedata.combining`), so `éclair` sorts with the `e`s,
     before `zebra`. The raw word is the last part of the sort key, so words that
     differ only by accent (`resume`, `résumé`) still get a fixed order.
   - The docstring has a doctest-style example, as in `textutils.py`.
2. **Add the line ``- `wordstats` `` to `docs/modules.md`**, in alphabetical order after `textutils`.
   I checked `scripts/check_modules.py` in the repo. It globs `src/testbed_utils/*.py` (except
   `__init__`) and exits non-zero for any module that has no ``- `<name>` `` line in `docs/modules.md`.
   `.factory/testing.md` runs it as the "modules" test layer, so without this line the gate fails.

## Decisions (auto mode, recorded for the MR reviewer)
The story leaves these open. Each choice is noted here, and each is a one-line change if the reviewer wants another one.
- **Alphabetical ties:** accents are ignored when comparing (see `_alpha_key`), so ties are
  alphabetical for accented Latin letters too, not only for ASCII. Other scripts sort by code point.
- **Hyphens and underscores split words:** `well-known` counts as `well` and `known`. The story covers only
  punctuation *around* a word and the apostrophe inside one. This is an **open decision for the reviewer**.
  No test fixes it in place.
- **Digits count as words:** `"3 apples"` gives `{"3": 1, "apples": 1}`. Dropping numbers would lose
  data the story does not say to drop.
- **Only the ASCII apostrophe `'` counts** as the apostrophe inside a word, which is the form the story names.
  The typographic `’` is treated as punctuation, so `don’t` becomes `don` and `t`. The function
  does not normalise `’`.
- **Case:** `str.lower()`. Keys are returned in lower case.
- **Return type:** a plain `dict` (not `Counter` or `OrderedDict`), as the signature says.
- **Not re-exported from `testbed_utils/__init__.py`:** the story asks only for the module.
  `textutils.word_count`, which counts words split on whitespace, stays as it is.

## Tests
New file `tests/test_wordstats.py`, using pytest classes as `tests/test_textutils.py` does:
- Case is ignored: `word_counts("The the") == {"the": 2}`.
- Punctuation around a word is stripped: `word_counts("Hello, world! Hello.") == {"hello": 2, "world": 1}`
  and `"'quoted'"` gives `{"quoted": 1}`.
- The apostrophe inside a word is kept: `"Don't stop, don't"` gives `{"don't": 2, "stop": 1}`.
- Order: compare `list(result.items())`, because comparing two dicts ignores order.
  `"b a c b a d b"` must give `[("b",3),("a",2),("c",1),("d",1)]`.
- Alphabetical ties with an accent: `list(word_counts("zebra éclair"))` must be `["éclair", "zebra"]`.
- An empty text, and a text of only punctuation and whitespace, give `{}`.

The build session runs `pytest tests/test_wordstats.py` and `python scripts/check_modules.py`.
The full `pytest` runs after the session.

## Left out
- There is no CLI entry point, no `__init__` re-export, and no change to `textutils`.

## Departures from the story
- **Added:** the `docs/modules.md` line, which the repo's modules check requires for every new module.
- **Behaviour the story leaves open, decided here** (see Decisions): hyphens and underscores split words,
  digits count as words, ties ignore accents, and only the ASCII `'` joins the parts of a word.
