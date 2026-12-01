# ELT-4 — slugify keeps non-ASCII letters as they are

## Context
Story ELT-4 asks that `testbed_utils.textutils.slugify` handle titles that contain non-ASCII letters (Hebrew, accented Latin). The story offered two behaviours: transliterate to ASCII, or keep the letters as they are.

**The developer chose "keep them as they are"** (Halo chat, 2026-12-01): "(b): keep the letters as they are. The changed slugs for accented titles are fine." So `"Café"` → `café`.

Today `slugify` (`src/testbed_utils/textutils.py:16`) does this:
1. normalizes with NFKD;
2. runs `encode("ascii", "ignore")`;
3. strips `[^\w\s-]`;
4. lowercases;
5. collapses runs of spaces and hyphens.

The result:
- Accents are stripped (`"Café"` → `cafe`).
- Letters that don't decompose are dropped (`"Straße"` → `strae`).
- Hebrew and every other non-Latin script vanish (`"שלום"` → `""`).

Repo: `play1-79db628f23`, branch `halo/feat/elt-4-20261201-123640`, target `main`. The repo has no AGENTS.md or CLAUDE.md. `.factory/testing.md` says the only gate is `pip install -e ".[test]" && pytest` (Python 3.12 in CI). No linter, formatter or doctest collection is configured.

## Rule the build follows
**Only letters change, and every other character keeps exactly today's treatment.** Done-when #1 asks for letters, and done-when #2 says nothing else changes.

- **Letters** (Unicode category `L*`), and the combining marks (`M*`) that follow a letter, are kept as written. The only changes are canonical composition (NFC) and lowercasing.
  - NFC, not NFKC, so compatibility letters are kept too: `ﬁ` stays `ﬁ`, full-width `Ａ` → `ａ`, `ª`, `𝐀`, and the Hebrew ligature `ﭏ` stay as they are.
  - NFC still composes `"Café"` (e + combining accent) into `café`.
  - Marks are kept because Python's `\w` does not match them. Without that, `"नमस्ते"` would become `नमसत`, and Hebrew niqqud would be lost.
- **Every other character** (digits, punctuation, symbols, spaces, and marks that do not follow a letter) goes through today's NFKD + ASCII-ignore step, unchanged.
  - So `²` → `2`, `①` → `1`, and Arabic-Indic digits `٣` are still dropped, exactly as today.
  - Slugs of titles without non-ASCII letters therefore do not change.

## Change

### 1. `src/testbed_utils/textutils.py`: `slugify` only
- Add a private generator next to the existing `_SLUG_*` regexes, roughly:
  ```python
  def _slug_chars(text):
      after_letter = False
      for ch in unicodedata.normalize("NFC", text):
          category = unicodedata.category(ch)[0]
          if category == "L" or (category == "M" and after_letter):
              after_letter = True
              yield ch
          else:
              after_letter = False
              yield unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii")
  ```
- In `slugify`, build the text from `"".join(_slug_chars(text))`. Then strip with the existing `_SLUG_STRIP_RE`, but keep a match if it is a combining mark (via a small `sub` callback; at this point marks remain only after letters). After that, apply the unchanged `.strip().lower()` and `_SLUG_COLLAPSE_RE`. `.lower()` is kept rather than `casefold()`, so `ß` stays `ß`.
- **Docstring, text only:** the slug is lowercase and hyphen-separated; letters in any script are kept as they are, with their accents and other marks; other non-ASCII characters are handled as before. No new example. The existing `'hello-world'` example stays true.
- `truncate`, `word_count`, `__init__.py`, `pyproject.toml` (no new dependency), README and every other module are untouched.

### What callers will see
- **Accepted by the developer:**
  - Accented titles get new slugs: `"Café au Lait"` was `cafe-au-lait` and is now `café-au-lait`.
  - Slugs are no longer ASCII-only.
- **Following from the developer's choice** (stated in the MR):
  - Titles with compatibility letters get new slugs. `"ﬁle Ａ"` was `file-a` and is now `ﬁle-ａ`.
  - Titles in any non-Latin script, which are dropped today, now appear in the slug.
  - `"İstanbul"` → `i̇stanbul` (i + combining dot), from Python's standard lowercasing.
- **Not changed:** non-letter characters, non-ASCII digits included.

### 2. `tests/test_textutils.py`: `TestSlugify`
- Replace `test_strips_accents` with `test_keeps_accents`: `"Café au Lait"` → `café-au-lait`.
- Keep `test_basic`, `test_collapses_whitespace_and_hyphens` and `test_empty` unchanged.
- Add these example tests:
  - `test_decomposed_accents_compose`: `slugify("Café") == slugify("Café") == "café"`.
  - `test_keeps_non_decomposable_latin`: `"Straße"` → `straße`, `"Łódź"` → `łódź`.
  - `test_keeps_hebrew`: `"שלום עולם"` → `שלום-עולם`, and the final letters `"ךםןףץ"` are kept.
  - `test_keeps_hebrew_niqqud`: `slugify("שָׁלוֹם") == unicodedata.normalize("NFC", "שָׁלוֹם")`.
  - `test_keeps_other_scripts`: `"Привет, мир!"` → `привет-мир`, `"東京 タワー"` → `東京-タワー`, `"नमस्ते"` → `नमस्ते`.
  - `test_keeps_compatibility_letters`: `"ﬁle Ａ"` → `ﬁle-ａ`, and `"ﭏ"` → `ﭏ`.
  - `test_mixed_scripts`: `"Hello שלום 2026"` → `hello-שלום-2026`.
  - `test_non_letters_unchanged`: `"x² ①"` → `x2-1`, `"٣"` → `""`, `"Café — Bar!"` → `café-bar`.
- Add two exhaustive tests, over every code point from U+0080 to `sys.maxunicode`:
  - `test_every_letter_kept_as_is`: for each code point of category `L*`, `slugify(c) == unicodedata.normalize("NFC", c).lower()`. This backs done-when #1.
  - `test_non_letters_unchanged_from_before`: for every other code point, `slugify(c)` equals today's result. The test computes today's result inline: NFKD, then ASCII-ignore, then the same strip, lower and collapse. This backs done-when #2 for non-letters.
  - A prototype of exactly this change, run on Python 3.14, gave 0 failures for both: about 141k letters and about 970k other code points, in under 1 s together. The tests use the running interpreter's Unicode database, so they stay consistent on CI's 3.12.

## Verification
From the repo root:
1. Run `pip install -q -e ".[test]" && pytest`. The suite should be green.
2. Spot-check: `python -c "from testbed_utils import slugify as s; print(s('Café au Lait'), s('Straße'), s('שלום עולם'), s('x² ①'))"` should print `café-au-lait straße שלום-עולם x2-1`.
3. Run `git diff --stat main...HEAD -- . ':!stories/'`. Only `src/testbed_utils/textutils.py` and `tests/test_textutils.py` should be listed.

Commit on the work branch with a message that references ELT-4. The platform pushes and opens the MR.

## MR description must state
- The developer chose "keep them as they are" (2026-12-01, Halo chat).
- What callers will see, as listed above. Separate what the developer accepted (accented titles) from what follows from that choice (compatibility letters, other scripts, `İ`).
- Non-letter characters keep today's treatment, and this is checked over every code point.
