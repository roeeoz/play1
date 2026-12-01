# ELT-4 — implementation log

## Choice
The developer chose to **keep non-ASCII letters as they are** (Halo chat, 2026-12-01: "(b): keep the letters as they are. The changed slugs for accented titles are fine."). So `"Café"` → `café`.

## What changed
- `src/testbed_utils/textutils.py`, `slugify` only:
  - A private `_slug_chars` generator NFC-normalizes the text and keeps letters (Unicode `L*`) and the combining marks that follow them as written.
  - Every other character goes through the old NFKD + ASCII-ignore step on its own.
  - The existing `_SLUG_STRIP_RE` strip keeps combining marks (a `_keep_mark` callback, since `\w` does not match marks). Then the unchanged `.strip().lower()` and collapse run.
  - The docstring no longer says "ASCII". The `'hello-world'` example still holds.
- `tests/test_textutils.py`, `TestSlugify`:
  - `test_strips_accents` is replaced by `test_keeps_accents`.
  - Added the example tests the plan lists: decomposed accents, `ß`/`Ł`, Hebrew with final letters and niqqud, Cyrillic/CJK/Devanagari, compatibility letters, mixed scripts, and non-letters.
  - Added two exhaustive tests over U+0080..`sys.maxunicode`:
    - every letter is kept (`NFC` + `lower`);
    - every non-letter gives exactly what the pre-ELT-4 `slugify` gave. The old function is reproduced inline in the test file.
- Nothing else in the package changed: `truncate`, `word_count`, `__init__.py`, `pyproject.toml` (no new dependency), and README are untouched.

No departures from the plan.

## What callers will see
- **Accepted by the developer:**
  - Accented titles get new slugs: `"Café au Lait"` was `cafe-au-lait` and is now `café-au-lait`.
  - Slugs are no longer ASCII-only.
- **Following from that choice:**
  - Compatibility letters are kept: `"ﬁle Ａ"` was `file-a` and is now `ﬁle-ａ`.
  - Non-Latin scripts (Hebrew, Cyrillic, CJK, …) used to be dropped and now appear in the slug.
  - `"İstanbul"` becomes `i̇stanbul` (i + combining dot above), from Python's standard `str.lower()`.
- **Not changed:** non-letter characters, non-ASCII digits included (`²` → `2`, `①` → `1`, `٣` dropped). The exhaustive test checks this for every code point.

## Verification
- `pip install -q -e ".[test]" && pytest` in the turn's virtualenv (Python 3.14.6): all tests pass, the two exhaustive tests included.
- The spot check `python -c "from testbed_utils import slugify as s; ..."` printed `café-au-lait straße שלום-עולם x2-1 i̇stanbul`, as the plan expects.
- `git diff --stat` lists only `src/testbed_utils/textutils.py` and `tests/test_textutils.py`.
- Security checklist: not applicable. No secrets, ID numbers, SQL, TLS, outbound hosts or dependencies are involved.

## Not verified here
- CI runs Python 3.12, which this machine does not have. The exhaustive tests read the running interpreter's Unicode database, so they check the code against 3.12's own data. The CI run at the head commit is the record for 3.12.
