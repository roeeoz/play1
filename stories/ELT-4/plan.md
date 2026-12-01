# ELT-4 — slugify can transliterate non-ASCII letters

## Context
Story ELT-4 asks that `testbed_utils.textutils.slugify` handle titles that contain non-ASCII letters (Hebrew, accented Latin). It should do one of two things: transliterate them to ASCII, or keep them as they are. The product owner has not chosen between the two.

Today `slugify` (`src/testbed_utils/textutils.py:16`) runs `unicodedata.normalize("NFKD", …)` and then `encode("ascii", "ignore")`. So it only half-transliterates (checked with Python 3):
- Accented Latin letters that decompose come out right: `"Café"` → `cafe`. `tests/test_textutils.py::test_strips_accents` locks this in.
- These 25 letters in U+00C0–U+017F (Latin-1 Supplement and Latin Extended-A) are **silently dropped**: `Æ Ð Ø Þ ß æ ð ø þ Đ đ Ħ ħ ı ĸ Ł ł Ŋ ŋ Œ œ Ŧ ŧ`. For example, `"Straße"` → `strae` and `"Łódź"` → `odz`.
- Hebrew is **dropped completely**: `"שלום"` → `""`.

Repo: `play1-79db628f23`, branch `halo/feat/elt-4-20261201-123640`, target `main`. The repo has no AGENTS.md or CLAUDE.md. `.factory/testing.md` says the only gate is `pip install -e ".[test]" && pytest`. No linter, formatter or doctest collection is configured.

## Decision: transliterate (default, put to the developer before the build)
The story leaves the choice to the PO, and each option breaks something:

| | Transliterate (`Café` → `cafe`) | Keep (`Café` → `café`) |
|---|---|---|
| Done-when #1 | **Not met for every letter.** Letters from scripts other than Latin and Hebrew (Cyrillic, Greek, Arabic, CJK…) are still dropped. Covering them needs a library such as `unidecode`, and a new dependency would break done-when #2. | Met for every letter, with no table and no dependency. |
| Existing slugs | Unchanged. The docstring already promises an "ASCII" slug, and `test_strips_accents` stays green. | **Changed** for every title with an accent (`cafe-au-lait` → `café-au-lait`), so URLs callers already have would differ. `test_strips_accents` is inverted, and the docstring stops promising ASCII. |

**Default: transliterate.** It leaves every slug that works today unchanged. The gap it leaves (other scripts dropped) is what the code does today, not a new break.

The build asks the developer first. If they choose **keep**, the build replaces the "Change" section below with this smaller change:
- Drop the `encode("ascii", "ignore")` step.
- Change `_SLUG_STRIP_RE` so it keeps Unicode letters and digits but drops combining marks. One way: run NFC normalization instead of NFKD, then strip `[^\w\s-]`. In Python 3, `\w` already matches Unicode letters.
- Invert `test_strips_accents` to expect `café-au-lait`.
- Add tests for Hebrew, Cyrillic and CJK titles.
- Update the docstring.

## Change (transliterate)

### Coverage, stated exactly
Every letter (Unicode category `L*`) in these ranges becomes non-empty ASCII:
- **Latin**: U+00C0–U+017F (Latin-1 Supplement and Latin Extended-A).
- **Hebrew**:
  - the Hebrew block letters U+05D0–U+05F2: the 27 letters including final forms, `ׯ`, and the Yiddish ligatures `װ ױ ײ`;
  - the Hebrew presentation forms U+FB1D–U+FB4F.

  A presentation form becomes ASCII because NFKD first breaks it into the base letters above (checked: `שׁ` → `ש`+mark, wide `ﬠ` → `ע`, `ﭏ` → `אל`).

Letters outside these ranges are **dropped, as today**. That covers Latin Extended-B, IPA and Latin Extended Additional (e.g. `ƒ`, `ǝ`) and every other script. The MR must say plainly that **done-when #1 is not met** for those letters.

### 1. `src/testbed_utils/textutils.py` (the only source file touched)
- Add `_TRANSLITERATION = str.maketrans({...})` next to the existing `_SLUG_*` regexes. It maps:
  - **The 25 Latin letters listed above**: `Æ æ→ae`, `Ð ð Đ đ→d`, `Ø ø→o`, `Þ þ→th`, `ß→ss`, `Ħ ħ→h`, `ı→i`, `ĸ→k`, `Ł ł→l`, `Ŋ ŋ→ng`, `Œ œ→oe`, `Ŧ ŧ→t`.
  - **Hebrew**, one consonant per letter with no vowel guessing:
    `א→a ב→b ג→g ד→d ה→h ו→v ז→z ח→ch ט→t י→y כ ך→k ל→l מ ם→m נ ן→n ס→s ע→a פ ף→p צ ץ→ts ק→k ר→r ש→sh ת→t`, plus `װ→vv ױ→vy ײ→yy ׯ→y`.
- In `slugify`, apply the table right after the existing normalization:
  ```python
  normalized = unicodedata.normalize("NFKD", text).translate(_TRANSLITERATION)
  ```
  The table runs after NFKD so that presentation forms are already base letters. Niqqud and other combining marks stay separate code points, and the existing ASCII-ignore step drops them.
- Update the docstring **text only**: Latin and Hebrew letters are transliterated to ASCII, and letters from other scripts are dropped. No new example.
- Nothing else in the module changes. Hebrew punctuation (maqaf `־`, geresh `׳ ״`) keeps today's behaviour: it is dropped.

### 2. `tests/test_textutils.py`: add to `TestSlugify`
Keep the existing four tests and add these:
- `test_transliterates_non_decomposable_latin`: `"Straße"`→`strasse`, `"Øresund"`→`oresund`, `"Łódź"`→`lodz`, `"Æsir Œuvre"`→`aesir-oeuvre`, `"Þór"`→`thor`.
- `test_transliterates_hebrew`: `"שלום עולם"`→`shlvm-avlm`.
- `test_hebrew_final_letters_and_ligatures`: `"ךםןףץ"`→`kmnpts`, `"װײ"`→`vvyy`.
- `test_hebrew_with_niqqud_matches_plain`: `slugify("שָׁלוֹם") == slugify("שלום")`.
- `test_hebrew_presentation_forms`: `slugify("שׁ")` (`שׁ`) == `"sh"`, and `slugify("ﭏ")` (`ﭏ`) == `"al"`.
- `test_mixed_hebrew_and_ascii`: `"Hello שלום 2026"`→`hello-shlvm-2026`.
- `test_every_covered_letter_becomes_ascii`: go through every code point in the three ranges above whose `unicodedata.category` starts with `L`, and assert `slugify(c)` is non-empty and `.isascii()`. This exhaustive test is what backs the coverage claim.

### Not changed
- `__init__.py`, `pyproject.toml` (no new dependency), README and every other module stay as they are. `slugify`'s signature and export are the same.
- The plan-folder docs under `stories/ELT-4/` belong to the platform.

## Verification
From the repo root:
1. Run `pip install -q -e ".[test]" && pytest`. The suite should be green, including the untouched `test_strips_accents` and the exhaustive coverage test.
2. Spot-check: `python -c "from testbed_utils import slugify as s; print(s('Café au Lait'), s('Straße'), s('שלום עולם'))"` should print `cafe-au-lait strasse shlvm-avlm`.
3. Run `git diff --stat main...HEAD -- . ':!stories/'`. Only `src/testbed_utils/textutils.py` and `tests/test_textutils.py` should be listed, which proves done-when #2.

Commit on the work branch with a message that references ELT-4. The platform pushes and opens the MR.

## MR description must state
- The behaviour, whether transliterate or keep, and that it was the developer's or PO's choice. For transliterate, also say how to switch to keep (see above).
- **Done-when #1 is not met** for letters outside the listed Latin and Hebrew ranges, which are still dropped. List the exact ranges covered.
- Hebrew uses a consonant-only mapping (`שלום`→`shlvm`), and several letters map to the same output: `א`/`ע`→`a`, `ט`/`ת`→`t`, `כ`/`ך`/`ק`→`k`, `ו`→`v` (as in `װ`→`vv`). Titles that differ only in those letters get **the same URL**. This is part of the URL behaviour the PO owns.
