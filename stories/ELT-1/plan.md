# ELT-1 — slugify handles non-ASCII letters

## Context

`testbed_utils.textutils.slugify` (`src/testbed_utils/textutils.py:16`) does
NFKD-normalise → `encode("ascii", "ignore")` → strip → lowercase → collapse.
Accented Latin letters that decompose (`é`, `ñ`, `ü`) already come out as ASCII
(`"Café au Lait"` → `cafe-au-lait`, pinned by `tests/test_textutils.py::test_strips_accents`).
Every letter NFKD does not reduce to ASCII is **silently dropped**. Checked
with Python's `unicodedata` over the ranges involved:

- all Hebrew letters: `U+05D0–U+05EA` (27, incl. final forms), plus
  `U+05EF` (yod triangle) and the Yiddish ligatures `U+05F0–U+05F2` (`װ ױ ײ`).
  A Hebrew-only title slugifies to `""`;
- the 44 Hebrew presentation-form letters `U+FB1D–U+FB4F`: all of them
  NFKD-decompose to letters in `U+05D0–U+05F2` plus combining marks, so they
  are covered once those base letters are;
- 25 Latin letters in `U+00C0–U+017F`:
  `Æ Ð Ø Þ ß æ ð ø þ Đ đ Ħ ħ ı ĸ Ł ł Ŋ ŋ Œ œ Ŧ ŧ`;
- in `U+0080–U+00BF`, only `µ` (micro sign), which NFKD turns into Greek `μ`.

## Decision held for the developer: transliterate or keep

The story leaves this open and says the two give callers different URLs, so
the build waits for the developer's answer. Options:

- **A. Transliterate Latin + Hebrew, no new dependency (the plan's default).**
  Matches what `slugify` already promises (docstring "lowercase, ASCII") and
  does for accented Latin today; no existing slug that is non-empty today changes
  except where letters were being dropped. Letters of other scripts (Cyrillic,
  Greek, CJK…) stay dropped — a departure from done-when 1's "every non-ASCII
  letter", stated in the docstring and MR description.
- **B. Transliterate every script via `unidecode`.** Meets "every" literally,
  but adds a pinned runtime dependency to `pyproject.toml`, which the story's
  "nothing else in the package changes" arguably rules out.
- **C. Keep letters as they are.** Meets "every" with no table and no
  dependency (drop the ASCII encode; `\w` already matches Unicode letters, and
  NFC instead of NFKD keeps `é` composed), but changes today's slug of every
  accented title (`cafe-au-lait` → `café-au-lait`), so `test_strips_accents`
  would be changed, not kept.

The rest of this plan details option A. If B or C is chosen, the steps change
as noted at the end.

## Change (option A) — `src/testbed_utils/textutils.py` only

1. Add a module-level `str.maketrans` table `_TRANSLIT` (next to the existing
   `_SLUG_*` regexes) for the letters NFKD does not reduce to ASCII:
   - Latin: `ß→ss, æ→ae, Æ→AE, œ→oe, Œ→OE, ø→o, Ø→O, ð→d, Ð→D, đ→d, Đ→D,
     þ→th, Þ→TH, ħ→h, Ħ→H, ı→i, ĸ→k, ł→l, Ł→L, ŋ→n, Ŋ→N, ŧ→t, Ŧ→T`
   - Hebrew (simplified consonantal scheme for unpointed text, one fixed value
     per letter; a final form maps like its base letter):
     `א→a, ב→b, ג→g, ד→d, ה→h, ו→v, ז→z, ח→ch, ט→t, י→y, כ ך→k, ל→l,
     מ ם→m, נ ן→n, ס→s, ע→a, פ ף→p, צ ץ→ts, ק→k, ר→r, ש→sh, ת→t,
     ׯ→y, װ→vv, ױ→vy, ײ→yy`
     (alef/ayin map to `a` so no letter vanishes; individual values can be
     tuned without touching the logic).
2. In `slugify`, apply `.translate(_TRANSLIT)` **after**
   `unicodedata.normalize("NFKD", …)` and before the ASCII encode. After NFKD
   because niqqud become combining marks that the existing encode drops, and
   presentation forms decompose to base letters the table then catches.
3. Update the docstring: non-ASCII Latin and Hebrew letters are transliterated
   to ASCII; letters of other scripts are dropped. Add an example
   `slugify("Straße")` → `'strasse'`.

**Stated exception: `µ` (U+00B5).** NFKD turns it into Greek `μ`; catching it
would mean mapping Greek `μ` too (half-transliterating Greek) or a second
translate pass before NFKD. It is a unit symbol in practice, so it stays
dropped, like other Greek, and is excluded from the exhaustive test by name.

No other function, module, `__init__.py`, `pyproject.toml` or README changes
(README does not mention slugify).

## Tests — `tests/test_textutils.py`, class `TestSlugify`

Keep the four existing tests unchanged. Add:

- `test_transliterates_latin_letters_nfkd_cannot_decompose`:
  `"Straße" → "strasse"`, `"Smørrebrød" → "smorrebrod"`, `"Łódź" → "lodz"`,
  `"Œuvre" → "oeuvre"`.
- `test_transliterates_hebrew`: `"שלום עולם"` → `"shlvm-avlm"`; a final form
  equals its base letter (`slugify("ם") == slugify("מ")`).
- `test_hebrew_with_niqqud_matches_unpointed`: `slugify("שָׁלוֹם") == slugify("שלום")`.
- `test_hebrew_presentation_forms`: `slugify("שׁ") == "sh"` (shin with
  shin dot) and `slugify("ﭏ") == "al"` (alef-lamed ligature).
- `test_mixed_scripts`: `"Café שלום 2026"` → `"cafe-shlvm-2026"`.
- `test_every_covered_letter_becomes_ascii`: for every `c` with `c.isalpha()`
  in `U+0080–U+017F` (except `µ`), `U+05D0–U+05F2` and `U+FB1D–U+FB4F`,
  `slugify(c)` matches `[a-z0-9-]+` (non-empty ASCII). This is done-when 1's
  check for the covered scope, and it guards the table's completeness.

## If the developer picks B or C

- **B:** add `unidecode` pinned (`unidecode==<current>`) to `dependencies` in
  `pyproject.toml`; replace the NFKD/encode pair with `unidecode(text)`; no
  table. Same tests, plus one Cyrillic and one Greek example; the exhaustive
  test covers every `isalpha()` code point in the BMP.
- **C:** NFC instead of NFKD, drop the ASCII encode; `test_strips_accents`
  becomes `"Café au Lait" → "café-au-lait"`; new tests that Hebrew,
  `ß`, Cyrillic etc. pass through lowercased; the exhaustive test checks that
  every BMP letter survives in its slug.

## Verification

Risk is low (one pure function, string in, string out). Proof is the unit
tests: `pip install -q -e ".[test]" && pytest` from the play1 root — the
repo's only gate per its `.factory/testing.md` (no linter or formatter
configured). Confirm the new exhaustive test fails against the current code and
passes after the change, and that the existing tests still pass.

The `verify` skill / review-and-fix / "PR into `main`" rules are in the
`harel-pdlc-marketplace` repo's CLAUDE.md, a read-only context repo here;
play1 has no CLAUDE.md or AGENTS.md. Commits go on the story's work branch
`halo/feat/elt-1-20261201-190254`; the platform pushes it and opens the merge
request into `main`, and the factory's own review runs on it.

## Assumptions for the MR reviewer

- Option A unless the developer chose otherwise.
- The Hebrew table is a fixed consonantal scheme (no vowel inference).
- `µ` is a stated exception (dropped).
