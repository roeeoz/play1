# Plan — QA-20261223-S4 color swatch page (story 4cde86fb)

## Context
The story asks for one static HTML page: a heading and three labelled colour boxes. Beside it goes a stdlib `unittest` test, and a screenshot of the page is taken so the requester can see it. Every change goes in `qa/20261223-s4/` of `play1`.

## The change (repo `play1`, branch `halo/feat/4cde86fb-20261223-145048`)
Three files are created in `qa/20261223-s4/`. Nothing else in the repository changes.

1. **`qa/20261223-s4/swatch.html`**: one self-contained HTML5 file.
   - It has `<!DOCTYPE html>`, `<html lang="en">`, `<meta charset="utf-8">` and `<title>QA S4 swatch</title>`.
   - The heading is `<h1>QA S4 swatch</h1>`.
   - It has three `<div class="swatch">` boxes. Each box shows its label as its text: `Red`, `Green` and `Blue`.
   - The backgrounds are `#d32f2f`, `#388e3c` and `#1976d2`, with white text.
   - A `<style>` block inside the page lays the boxes out in a row, about 120×120 px each.
   - There is no JavaScript, and nothing is loaded from outside the file (no stylesheet, font or image).
2. **`qa/20261223-s4/test_swatch.py`**: uses only `unittest` and `pathlib`.
   - It reads `Path(__file__).resolve().parent / "swatch.html"` as UTF-8, so it works from any directory.
   - `test_heading` checks that `<h1>QA S4 swatch</h1>` is present.
   - `test_labels` uses `subTest` to check that `>Red<`, `>Green<` and `>Blue<` are present. That matches each label as the text of an element, not as a colour name in the CSS.
   - The file ends with `if __name__ == "__main__": unittest.main()`.
3. **`qa/20261223-s4/swatch.png`**: the screenshot of the page.
   - It is committed so the requester can see it in the merge request after the build pod is gone.
   - The build's reply shows it too, and the log names its path.

## Decisions
- **The screenshot is committed inside the folder.** "So I can see it" needs an image that outlasts the session. A file under `/tmp` on the build pod does not. The folder rule allows it, and "one file" refers to the page. Undoing it means deleting one file. The repo has no committed images today, so this PNG is the first.
- **The screenshot is taken with the Playwright CLI, with no substitute.** I checked during planning: `/usr/local/bin/playwright` exists and `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` holds `chromium-1254` and `chromium_headless_shell-1254`. An earlier story (`stories/c51f6616/implementation-log.md`) took its screenshot with `playwright screenshot` the same way. If the CLI or its browser is missing or fails at build time, the build does not install anything or switch to another tool. It commits the page and the test, and ends its turn with `environment: playwright CLI / Chromium for the screenshot`.
- **The test runs on its own, not in the repo's pytest gate.** I read `pyproject.toml`: it sets `[tool.pytest.ini_options] testpaths = ["tests"]`, so neither `pytest` nor CI (`.github/workflows/ci.yml` runs plain `pytest`) collects files under `qa/`. Wiring it in would need a change outside the folder, which the story forbids. The test runs as `python3 qa/20261223-s4/test_swatch.py`. The earlier QA folder `qa/20261110-s3/` also has a test that runs on its own (`test_hello.sh`).
- **No server and no `.factory/start.sh` entry.** The page is a static file and is opened directly.

## Verification (build session)
1. Run `python3 qa/20261223-s4/test_swatch.py -v`: 2 tests pass, and `test_labels` runs 3 subtests.
2. Make the screenshot with `playwright screenshot --viewport-size=600,300 file://$PWD/qa/20261223-s4/swatch.html qa/20261223-s4/swatch.png`, run from the repo root.
   - Then open the PNG with Read and check that the heading and the three labelled, coloured boxes are visible.
   - If this step fails, see the stop rule in *Decisions*.
3. Run `git diff --stat main...HEAD`: the only paths are `qa/20261223-s4/*` and the platform's own `stories/4cde86fb/*`.
4. Run the repo's declared gate (`.factory/testing.md`): `pytest`, in the existing environment.
   - This only confirms that nothing outside the folder moved.
   - If the package or `pytest` isn't installed there, the step is skipped and the log says so. Nothing is installed from a package index for it.

## Left out
- Adding the test to pytest or CI, because that needs a change outside the folder.
- Any check beyond the heading and the three labels. The story names only those, so the test has no "no script" check.

## Departures from the story
- **Files under `stories/4cde86fb/` (`plan.md`, `implementation-log.md`).** The platform writes them as its record of the story, and the story itself does not. I read "change nothing outside `qa/20261223-s4/`" as covering the product change, not the platform's plan and log. A story that changes only that folder opens a merge request because of that folder alone.
- **A screenshot is committed as a third file in the folder** (`swatch.png`). The story asks for a screenshot but doesn't say where it goes. It is committed so the requester can still see it after the build pod is gone.
