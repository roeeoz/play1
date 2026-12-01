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
and leaves the choice open.

## Decisions

- **Developer: keep the letters as they are (option C).** The developer
  accepted that today's slugs for accented titles change
  (`cafe-au-lait` → `café-au-lait`). `slugify` stops promising ASCII output.
  The MR description states this.
- **Developer's choice, asked before the build: combining marks.**
  The marks are Unicode category M: Hebrew niqqud, the vowel signs of Indic
  scripts and Thai, and any accent NFC cannot compose. Options:
  - **Strip them, as `_SLUG_STRIP_RE` does today (default in this plan).**
    `"שָׁלוֹם"` and `"שלום"` give the same slug, but Indic and Thai words lose
    their vowel signs (`"हिन्दी"` → `हनद`).
  - **Keep them.** Every word stays intact (`"हिन्दी"` → `हिन्दी`), but pointed
    and unpointed Hebrew give different slugs (`"שָׁלוֹם"` stays pointed).

  The plan details the default and notes below what changes for "keep".

## Change — `src/testbed_utils/textutils.py`, `slugify` only

```python
normalized = unicodedata.normalize("NFC", text)
stripped = _SLUG_STRIP_RE.sub("", normalized).strip().lower()
return _SLUG_COLLAPSE_RE.sub("-", stripped)
```

1. **NFC instead of NFKD, and no ASCII encode.** NFC composes `e` + `◌́` into
   `é`, so decomposed and precomposed input give the same slug. NFC has no
   compatibility folding, so every letter is kept as it is, including
   compatibility forms: `ﬁ`, fullwidth `Ａ`, Hebrew presentation forms. NFKC
   would fold those to other letters (`ﬁ` → `fi`), which is transliteration.
   Non-ASCII digits such as `²` are kept too (today `²` → `2`).
2. **Today's order is kept** (strip, then `strip()`, then lower). Both
   regexes are unchanged. On a `str` pattern, `\w` matches every character for
   which `str.isalnum()` is true, plus `_`, so every letter passes the strip.
   One consequence of lowering last: `"İ".lower()` is `i` + U+0307, so
   `"İstanbul"` → `i̇stanbul`. That is Python's own lowercase of the letter.
3. **Docstring:** a lowercase, hyphen-separated slug; letters of any script
   are kept (NFC-composed and lowercased); punctuation and combining marks are
   removed. Keep the `Hello, World!` example; add `slugify("Café")` → `'café'`.

**If the developer picks "keep marks":** replace the `_SLUG_STRIP_RE.sub` call
with a filter that also keeps category-M characters, e.g.
`"".join(c for c in normalized if c.isalnum() or c in "_-" or c.isspace() or unicodedata.category(c).startswith("M"))`,
and delete `_SLUG_STRIP_RE`, which is then unused. The niqqud test changes to
expect the pointed form, and the Hindi test expects `हिन्दी`.

No other function, module, `__init__.py`, `pyproject.toml` or README changes
(README does not mention slugify). No new dependency.

## Tests — `tests/test_textutils.py`, class `TestSlugify`

- `test_basic`, `test_collapses_whitespace_and_hyphens`, `test_empty`: unchanged.
- `test_strips_accents` → rename `test_keeps_accents`:
  `slugify("Café au Lait") == "café-au-lait"` (accepted by the developer).
- Add:
  - `test_keeps_hebrew`: `"שלום עולם"` → `"שלום-עולם"`.
  - `test_drops_niqqud`: `slugify("שָׁלוֹם") == "שלום"`.
  - `test_keeps_other_scripts`: `"Straße"` → `"straße"`, `"Привет мир"` →
    `"привет-мир"`, `"Ελλάδα"` → `"ελλάδα"`.
  - `test_drops_combining_vowel_signs`: `"हिन्दी"` → `"हनद"` (pins the
    default; flips under "keep marks").
  - `test_decomposed_input_matches_precomposed`: `slugify("Café") == "café"`.
  - `test_keeps_compatibility_letters`: `"ﬁle"` → `"ﬁle"`, `"ＡＢＣ"` → `"ａｂｃ"`.
  - `test_every_letter_is_kept`: this is done-when 1's check. For every code
    point `c` from U+0080 to U+10FFFF with `c.isalpha()`, assert that
    `slugify(c)` equals `c` NFC-normalised, with combining marks removed, then
    lowercased. A small helper in the test removes marks by
    `unicodedata.category`. This asserts the exact value, so a letter that was
    dropped or replaced fails the test. There are no exclusions.

## Verification

Risk is low (one pure function, string in, string out). The visible effect is
the slug callers get.

- **Gate:** `pip install -q -e ".[test]" && pytest` from the play1 root. This
  is the repo's only gate, per `.factory/testing.md`; no linter or formatter is
  configured. CI runs it on Python 3.12.
- **Before and after:** confirm the new tests fail against the current code
  and pass after the change.
- **Prototype already run:** the pipeline above was run in a scratch
  directory outside the repo with `uv run --python` under Python 3.10.20
  (Unicode 13), 3.12.13 (Unicode 15) and 3.14.6 (Unicode 16).
  - The exact-value check above held for every letter: 131,189, 136,052 and
    140,976 letters respectively, with no mismatch and no empty slug.
  - The examples gave the values in the tests.
  - The keep-marks variant passed the same check with `NFC(c).lower()` as the
    expected value.
- **Build:** runs the repo's tests under 3.12 (`uv run --python 3.12`) as
  well as the default interpreter. The loop over U+10FFFF takes a few seconds.

Rules: the workspace's CLAUDE.md says "A repository's own instructions apply
to work in it". The `verify` skill and the review-and-fix rule are in the
`harel-pdlc-marketplace` repo's CLAUDE.md, a read-only context repo here.
play1 has no CLAUDE.md or AGENTS.md; its `.factory/testing.md` is the rule
followed. Commits go on `halo/feat/elt-1-20261201-190254`. The platform pushes
the branch, opens the merge request into `main` and runs its own review.

## Assumptions for the MR reviewer

- Keep letters (developer's choice); accented slugs change.
- NFC, not NFKC: compatibility letters (`ﬁ`, fullwidth) are kept, not folded.
- Combining marks are stripped (default), unless the developer chooses to keep them.
- `İ` lowercases to `i̇`, which is Python's `str.lower()`.
