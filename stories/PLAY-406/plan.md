# PLAY-406 — QA-20261230-S3 A: make a slug

## Context
PLAY-406 asks for `make_slug(text: str) -> str` in a new `src/testbed_utils/qa_s3.py`,
tested in `tests/test_qa_s3.py`. The rules come from four places. The ticket has no epic,
and the Confluence page has no comments. Each rule is quoted word for word:
- **Ticket description:** "lower case, with each run of characters that are not a-z or 0-9
  replaced by one dash, and no dash at the start or the end."
  Acceptance: `make_slug("Hello, World!")` returns `"hello-world"`.
- **Attached `slug-extra-rule.txt`:** "An ampersand (&) is written as the word "and":
  make_slug("Salt & Pepper") returns "salt-and-pepper"." The file says nothing about an `&`
  with no spaces around it.
- **Confluence "QA-20261230-S3 slug rules" (page 63078409):** "A slug is never longer than
  24 characters. When the text gives a longer one, cut it at 24 characters and remove a dash
  left at the end of the cut." This is a plain character cut, not a word-boundary cut.
  **The developer has overridden the limit: a slug is at most 20 characters, not 24.** The
  cut-and-trim rule is otherwise unchanged.
- **Jira comment (Roee Oz):** "when nothing is left of the text (for example "!!!" or an
  empty string), return "untitled"."

PLAY-406 blocks PLAY-405. PLAY-405's description adds `shout_slug` in `src/testbed_utils/qa_s3b.py`
and says it "returns `make_slug(text)` from `testbed_utils.qa_s3`". The module path and function
name therefore stay exactly as given.

## Change (repo `play1-79db628f23`, new files only)
1. **`src/testbed_utils/qa_s3.py`**: a module docstring, the private constants `_MAX_LENGTH = 20`
   and `_FALLBACK = "untitled"`, and `make_slug`. It uses only stdlib `re` and does these steps
   in this order:
   1. `text.replace("&", " and ")`
   2. `.lower()`
   3. `re.sub(r"[^a-z0-9]+", "-", …)`
   4. `.strip("-")`
   5. `[:_MAX_LENGTH].rstrip("-")`
   6. return the result, or `_FALLBACK` when it is empty.

   The docstring carries `>>> make_slug("Hello, World!")` → `'hello-world'`.
2. **`tests/test_qa_s3.py`**: plain pytest tests through `from testbed_utils.qa_s3 import make_slug`.

## Decisions
- **`&` becomes `" and "`, padded with spaces.** The padding melts into the dash runs, so
  `"Salt & Pepper"` still gives `"salt-and-pepper"`. `"A&B"` gives `"a-and-b"` rather than
  `"aandb"`, and a lone `"&"` gives `"and"`. The attachment leaves the unspaced case open;
  this reading keeps "and" a separate word. The developer confirmed `"a-and-b"`.
- **Strictly `a-z0-9`, no transliteration**, as the ticket says. `"Café au Lait"` gives
  `"caf-au-lait"` and `"snake_case"` gives `"snake-case"`. The plan doesn't reuse
  `textutils.slugify` (`src/testbed_utils/textutils.py:16`) because its rules differ: it keeps
  `_` and transliterates accents.
- **Order:** the cut comes after the dash collapse and trim, and the `"untitled"` fallback comes
  last. A cut can't leave an empty string, because the first character is never a dash.
- **Constants are private.** This adds no API surface beyond `make_slug`, and `make_slug` is not
  added to `testbed_utils/__init__.py`.
- **The doctest is actually run.** pytest here doesn't use `--doctest-modules`. The test file
  calls `doctest.testmod(qa_s3)` and asserts `attempted > 0` and `failed == 0`, the same pattern
  as `tests/test_numutils.py:95` and `tests/test_hello.py:27`.

## Tests (`tests/test_qa_s3.py`)
| Input | Expected | Covers |
| --- | --- | --- |
| `"Hello, World!"` | `"hello-world"` | Acceptance criterion |
| `"  --Hi--  "` | `"hi"` | No dash at either end |
| `"Salt & Pepper"` | `"salt-and-pepper"` | Attachment rule |
| `"A&B"` | `"a-and-b"` | The `&` padding decision |
| `"&"` | `"and"` | Lone `&` |
| `"!!!"` | `"untitled"` | Comment rule |
| `""` | `"untitled"` | Comment rule |
| `"abcdefghijklmnopqrstuvwxyz"` | `"abcdefghijklmnopqrst"` | Plain cut at 20 |
| `"The quick brown fox jumps over the lazy dog"` | `"the-quick-brown-fox"` | Dash left at the cut is removed (20th char is `-`) |

Plus the doctest run described above.

## Left out
- No change to `textutils.slugify`, `__init__.py`, README or CI.
- PLAY-405 (`shout_slug`) is its own story.

## Departures from what was asked
- **Length limit is 20, not 24** as the Confluence page says: the developer asked for this.
- The `&` padding (`"A&B"` → `"a-and-b"`) is a choice the sources leave open; the developer confirmed it.
- **Added beyond the request:** a docstring example on `make_slug` and a test that runs it with
  `doctest.testmod`. The repository already does this for `numutils` and `hello`.

## Verification
Run `pip install -q -e ".[test]" && pytest` from the repo root, as `.factory/testing.md` says.
`tests/` is collected through `testpaths`.
