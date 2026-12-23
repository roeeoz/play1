# Plan: QA-20261223B-S3 C notice page (story 19ed70b3)

## Context
The story asks for a tiny static HTML page with the heading "Closed on Friday", and a pytest test that reads the file and checks that heading. No other file changes. The story is done when `pytest` passes.

## The change: repository `play1`
These are the only two files the build creates. It changes no existing file.

1. **Create `qa/20261223b-s3/notice.html`.** This is a small, complete HTML5 document, UTF-8, ending with a newline:
   ```html
   <!DOCTYPE html>
   <html lang="en">
   <head>
   <meta charset="utf-8">
   <title>Notice</title>
   </head>
   <body>
   <h1>Closed on Friday</h1>
   </body>
   </html>
   ```
2. **Create `tests/test_qa_20261223b_s3_notice.py`.** It follows the pattern of the existing `tests/test_qa_20261223b_s3_motto.py`:
   - `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`
   - `NOTICE_PATH = REPO_ROOT / "qa" / "20261223b-s3" / "notice.html"`
   - It has one test. The test reads the file as UTF-8 and parses it with the standard library's `html.parser.HTMLParser`: a small subclass collects the text inside `<h1>`. The test then asserts that the heading text, stripped of surrounding whitespace, is `"Closed on Friday"`. The test checks only the heading, as the story asks. It adds no new dependency.

## Decisions
- **The page title is `Notice`.** The story leaves the title open, and "complete page" calls for one. The test does not check it.
- **No config or `conftest.py` change.** `pyproject.toml` already has `[tool.pytest.ini_options] testpaths = ["tests"]`, and pytest collects `test_*.py` files by default. The new file is picked up as-is, as `test_qa_20261223b_s3_motto.py` is.
- **No effect on the existing `qa/20261223b-s3/serve.py`.** I checked it: it builds its page in code (`render_page()`), answers only `/`, and returns 404 for every other path. It never reads files from the folder, so neither it nor `tests/test_qa_20261223b_s3_web.py` sees the new file.

## Tests / verification
From the repo root, run the setup and gate named in `.factory/testing.md` (`local-test-gate`): `pip install -q -e ".[test]" && pytest`. CI runs the same steps in the `test` job of `.github/workflows/ci.yml`. The whole suite must pass, including the new test.

## Where this departs from the story
- "Change no other file": besides the two files, the build also writes `stories/19ed70b3/implementation-log.md`. This is the platform's standard build log in the story's plan folder, which every build keeps. It is not product code and does not open a merge request by itself.

## Left out
- Any server or route for the page. The story asks only for a static file.
- Tests of the page's structure beyond the heading.
