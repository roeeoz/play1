# textutils.py — function notes

Functions in `play1/src/testbed_utils/textutils.py`. Tests: `tests/test_textutils.py`.

- **`slugify(text)`**: turns text into a lowercase ASCII slug with words joined by hyphens.
  Example: `slugify("Hello, World!")` → `'hello-world'`
- **`truncate(text, max_length, suffix="...")`**: cuts text to at most `max_length` characters, and the suffix counts toward that limit.
  Example: `truncate("hello world", 8)` → `'hello...'`
- **`word_count(text)`**: counts the words in text, splitting on whitespace.
  Example: `word_count("the quick  brown fox")` → `4`
- **`shout(text)`**: upper-cases text and adds `!` at the end.
  Example: `shout("hello")` → `'HELLO!'`
- **`whisper(text)`**: lower-cases text and adds `...` at the end.
  Example: `whisper("Hello")` → `'hello...'`
- **`reverse_text(text)`**: reverses the order of the characters in text.
  Example: `reverse_text("hello")` → `'olleh'`

`reverse_text` is not exported from the package. Import it from `testbed_utils.textutils`.
