# Plan: QA-20261223-S3, a second line on the greeting page

## Context

The greeting page in `qa/qa_20261218_s1_web.py` is served on :8000 by `.factory/start.sh`. Under its existing paragraph it must show one more line: `Hello from QA-20261223-S3`. That text lives in a new file, `qa/20261223-s3/greeting.txt`, and the page reads it from there. The story asks for one small test and no other change.

Repo facts, checked in the checkout:
- **The page's paragraphs.** `render_page()` emits `<h1>{GREETING}</h1>` followed by exactly one paragraph, `<p>Served from the story preview</p>` (`qa/qa_20261218_s1_web.py:22-23`). That paragraph is the "existing paragraph" the story means.
- **How the greeting is inserted.** `GREETING` goes into the page through a plain f-string, without HTML-escaping (`qa/qa_20261218_s1_web.py:22`).
- **What the existing test checks.** `tests/test_qa_20261218_s1_web.py` only uses substring checks (`... in page` / `... in body`, lines 20, 25, 40-41). None of them is a full-page or end-of-page match, so a line added after the paragraph leaves it passing, unedited.
- **Where tests run from.** `pyproject.toml:28` sets `testpaths = ["tests"]`, and the CI step runs `pytest` (`.github/workflows/ci.yml:23-24`, also described in `.factory/testing.md`). Only tests under `tests/` run in CI.
- **How tests load the module.** The existing test loads the module by file path with `importlib.util` (it is not a package).

## Change (repo `play1`)

| File | Change |
|---|---|
| `qa/20261223-s3/greeting.txt` (new) | One line: `Hello from QA-20261223-S3`, ending with a newline. |
| `qa/qa_20261218_s1_web.py` (modify) | Add `import pathlib` and `S3_GREETING_PATH = pathlib.Path(__file__).resolve().parent / "20261223-s3" / "greeting.txt"`. In `render_page()`, read the file as UTF-8, `.strip()` it and emit `<p id="s3-line" class="qa-line">{text}</p>\n` right after the `Served from the story preview` paragraph. Change nothing else in the module. |
| `tests/test_qa_20261223_s3_greeting.py` (new) | One test (see below). |

## Decisions

- **When the file is read.** It is read on every `render_page()` call, not once at import. Two reasons: an edit to `greeting.txt` shows on the next request without a restart, and the test can point the module-level `S3_GREETING_PATH` at another file.
- **Where the path comes from.** The path is relative to the module's own location, not the working directory. That works both from `start.sh` (which runs from the repo root) and from pytest.
- **Missing `greeting.txt`: the page fails.** The developer decided this in chat. `render_page()` does not catch the read error, so the request fails: the standard-library server prints the `FileNotFoundError` traceback, closes the connection without sending a response (no 500; the client sees "remote end closed connection"), and keeps serving later requests. Checked with a throwaway `http.server` handler that reads a missing file. The missing file gets noticed in the log and in the browser. No fallback code and no test check for this case.
- **Markup.** The new line is a `<p>` with the attributes `id="s3-line"` and `class="qa-line"`, in that order, as the developer asked in chat. The order is fixed because the test matches the exact markup. The text is not HTML-escaped, the same as `GREETING` today.

## Test

`tests/test_qa_20261223_s3_greeting.py` holds one test function. It loads the module by path, as the existing web test does, and checks two things:
1. `render_page()` contains `<p>Served from the story preview</p>\n<p id="s3-line" class="qa-line">Hello from QA-20261223-S3</p>`. This checks the shipped text, its `id="s3-line"` and `class="qa-line"` attributes and its place under the existing paragraph.
2. With `monkeypatch.setattr(module, "S3_GREETING_PATH", tmp_file)`, where `tmp_file` is a `tmp_path` file holding other text (e.g. `Temp line`), `render_page()` shows `<p id="s3-line" class="qa-line">Temp line</p>` and no longer shows the shipped line. This proves the page reads the line from the file and does not hardcode it. This second check is the only thing in the test that shows the story's "read it from there" is met: check 1 alone would also pass with the line hardcoded. So the test stays one test, with this extra check.

Check 1 matches exact markup. That is safe because `render_page()` builds the page from unindented string literals, each ending in a single `\n`, and `"<p>Served from the story preview</p>\n"` is its own literal (`qa/qa_20261218_s1_web.py:23`). The new `<p id="s3-line" class="qa-line">` line goes directly after that literal.

Verification:
- Run `pip install -e ".[test]" && pytest`, the documented gate (`.factory/testing.md`; the `test` extra is declared in `pyproject.toml`); the whole suite must pass, including the unchanged S1 web tests.
- Optionally run `PORT=8000 python3 qa/qa_20261218_s1_web.py` and `curl localhost:8000/` to see the new line.

## Departures / left out

- **`id="s3-line"` and `class="qa-line"` on the new `<p>`.** The story doesn't ask for them; the developer asked for them in chat, and the test checks both.
- **The test is a new file, not part of the existing test file.** The story's "change nothing else" is read as leaving `tests/test_qa_20261218_s1_web.py` untouched. The new test goes under `tests/` so that CI collects it.
- **Left out:** no changes to `.factory/start.sh`, the page title, the heading or the existing paragraph.
