# ELT-1 — slugify keeps non-ASCII letters

## Context

`testbed_utils.textutils.slugify` (`src/testbed_utils/textutils.py:16`) does
NFKD-normalise → `encode("ascii", "ignore")` → strip punctuation
(`_SLUG_STRIP_RE`, `[^\w\s-]`) → `strip()` → lowercase → collapse whitespace
and hyphens (`_SLUG_COLLAPSE_RE`). Accented Latin is reduced to ASCII
(`"Café au Lait"` → `cafe-au-lait`). Every letter NFKD cannot reduce to ASCII
is silently dropped: a Hebrew-only title gives `""`, `"Straße"` gives `strae`,
and Cyrillic, Greek and CJK vanish.

The story asks that every non-ASCII letter be either transliterated or kept,
and leaves the choice open. Its second done-when is "Nothing else in the
package changes".

## Decisions

- **Developer: keep the letters as they are (option C).** The developer
  accepted that today's slugs for accented titles change
  (`cafe-au-lait` → `café-au-lait`). `slugify` stops promising ASCII output.
  The MR description states this.
- **Developer: keep combining marks** (Unicode category M: Hebrew niqqud,
  Indic and Thai vowel signs). Words in every script stay intact
  (`"हिन्दी"` → `हिन्दी`). Pointed and unpointed Hebrew give different slugs
  (`"שָׁלוֹם"` stays pointed).
- **Plan: every other character gets exactly today's treatment** (done-when 2).
  Characters that are neither letters nor marks still go through today's
  NFKD → ASCII → punctuation strip. So `"Brand™"` stays `brandtm`, `"x² ½ ①"`
  stays `x2-12-1`, and non-ASCII digits such as `١٢٣` are still dropped.
  Only letters and marks change behaviour.

## Change — `src/testbed_utils/textutils.py`, `slugify` only

```python
def _slug_char(c: str) -> str:
    if c.isalpha() or unicodedata.category(c).startswith("M"):
        return c
    ascii_c = unicodedata.normalize("NFKD", c).encode("ascii", "ignore").decode("ascii")
    return _SLUG_STRIP_RE.sub("", ascii_c)


def slugify(text: str) -> str:
    kept = unicodedata.normalize("NFC", "".join(map(_slug_char, text)))
    return _SLUG_COLLAPSE_RE.sub("-", kept.strip().lower())
```

1. **Letters and marks are kept as typed.** Every other character keeps
   today's path, applied per character: for anything that isn't a letter or a
   mark, NFKD of the string and NFKD per character give the same ASCII.
   `_SLUG_STRIP_RE` and `_SLUG_COLLAPSE_RE` are both unchanged and kept. The
   strip regex still only ever sees ASCII, as today, so there is no question of
   how `\w` treats wider Unicode.
2. **NFC after the filter.** It composes `e` + `◌́` into `é`, so decomposed and
   precomposed input give the same slug. It runs after the filter so that a
   symbol whose canonical decomposition holds a combining mark (U+2ADC, the
   musical notes `U+1D15E–1D164`) is dropped whole, as today, and does not
   leave its mark behind. Within letters, NFC only produces canonically
   equivalent text (Unicode's definition of "the same text"): for example
   U+212B `Å` (angstrom sign) → U+00C5 `Å`, and U+0958 `क़` → `क` + nukta.
   That is this plan's reading of "kept as they are".
3. **Today's order is kept**: filter, then `strip()`, then lower, then
   collapse. `"İ".lower()` is `i` + U+0307, so `"İstanbul"` → `i̇stanbul`.
   That is Python's own lowercase, and the mark is kept like any other.
4. **Docstring:** a lowercase, hyphen-separated slug. Letters and combining
   marks of any script are kept (NFC-composed, lowercased). Other characters
   are reduced to ASCII as before, and punctuation is removed. Keep the
   `Hello, World!` example; add `slugify("Café")` → `'café'`.

`_slug_char` is a private, `_`-prefixed helper, the repo's convention for
module internals (`_SLUG_STRIP_RE`). Nothing is deleted. Grep for
`_SLUG_STRIP_RE` across the repo: its only use is `slugify`. Nothing else in
`src/` or `tests/` imports it, and `__init__.py` re-exports only `slugify`,
`truncate` and `word_count`. No other function, module, `pyproject.toml` or
README changes. No new dependency.

## Tests — `tests/test_textutils.py`, class `TestSlugify`

- `test_basic`, `test_collapses_whitespace_and_hyphens`, `test_empty`: unchanged.
- `test_strips_accents` → rename `test_keeps_accents`:
  `slugify("Café au Lait") == "café-au-lait"` (accepted by the developer).
- Add:
  - `test_keeps_hebrew`: `"שלום עולם"` → `"שלום-עולם"`.
  - `test_keeps_niqqud`: `slugify("שָׁלוֹם") == "שָׁלוֹם"`.
  - `test_keeps_other_scripts`: `"Straße"` → `"straße"`, `"Привет мир"` →
    `"привет-мир"`, `"Ελλάδα"` → `"ελλάδα"`.
  - `test_keeps_combining_vowel_signs`: `"हिन्दी"` → `"हिन्दी"`.
  - `test_decomposed_input_matches_precomposed`: `slugify("Café") == "café"`.
  - `test_keeps_compatibility_letters`: `"ﬁle"` → `"ﬁle"`, `"ＡＢＣ"` → `"ａｂｃ"`.
  - `test_non_letters_as_before`: `"Brand™"` → `"brandtm"`,
    `"x² ½ ①"` → `"x2-12-1"`, `"١٢٣"` → `""`.
  - `test_every_letter_is_kept`: this is done-when 1's check. For every code
    point `c` from U+0080 to U+10FFFF with `c.isalpha()`, assert
    `slugify(c) == unicodedata.normalize("NFC", c).lower()`. It asserts the
    exact value, so a letter that was dropped or replaced fails the test.
  - `test_every_other_character_unchanged`: this is done-when 2's check. Copy
    today's `slugify` verbatim into the test module as `_previous_slugify`, as
    a fixed oracle. Then, for every code point (surrogates skipped) that is
    neither a letter nor category M, assert
    `slugify(c) == _previous_slugify(c)`.

## Verification

Risk is low (one pure function, string in, string out). The visible effect is
the slug callers get.

- **Gate:** `pip install -q -e ".[test]" && pytest` from the play1 root. This
  is the repo's test gate, per `.factory/testing.md`; no linter or formatter
  is configured. CI runs it on Python 3.12.
- **Before and after:** confirm the new letter tests fail against the current
  code and pass after the change.
- **Prototype already run:** the code above was run in a scratch directory
  outside the repo with `uv run --python` under Python 3.10.20 and 3.12.13.
  - Both exhaustive checks passed: zero letter mismatches, and zero changes
    from today for any non-letter, non-mark code point.
  - Every example in the tests gave the value listed.
- **Build:** runs the tests under 3.12 (`uv run --python 3.12`) as well as
  the default interpreter. The two loops over U+10FFFF take a few seconds.

**Rules.** The workspace's CLAUDE.md says "A repository's own instructions
apply to work in it".

- play1 has no CLAUDE.md or AGENTS.md.
- Its own rules are in `.factory/`:
  - `testing.md`, the gate above.
  - The `repo-gate` skill (Python under `src/`, tests under `tests/`, no file
    over 200 KB). This change keeps those rules.
  - A glossary skill and a reviewer for invoices code, which do not apply here.
- The `verify` skill and the review-and-fix rule are in the read-only
  `harel-pdlc-marketplace` repo's own CLAUDE.md.

Commits go on `halo/feat/elt-1-20261201-190254`. The platform pushes the
branch, opens the merge request into `main` and runs its own review.

## Assumptions for the MR reviewer

- Keep letters and combining marks (developer's choices); accented slugs change.
- Non-letters, non-marks: exactly today's result (`™` → `tm`, `²` → `2`, non-ASCII digits dropped).
- NFC is applied to the kept text. Canonically equivalent letters such as the
  angstrom sign come out in their composed form.
- `İ` lowercases to `i̇`, which is Python's `str.lower()`.
- A combining mark typed straight after removed punctuation joins the letter
  before it (`"a!́b"` → `áb`). This is rare in titles.
