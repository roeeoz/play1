# Plan: teal accent color on the dashboard page

## Context
The story asks for the dashboard page's accent color to become teal: `#0b7a6f` in light mode and `#2a9d8f` in dark mode. It also asks for a browser check with Details open, with a screenshot in each color scheme.

The repo `play1` (target branch `e2e-pod-browser`) is a small static page served by `server.js`. The whole page is two files:
- `public/index.html` holds an `h1`, a button `#toggle` labelled **Details**, and a hidden `<p id="details">12 recordings this week</p>`. Clicking the button unhides that text. The file has no inline styles or colors.
- `public/styles.css` defines the accent as one variable, `--accent`. The variable is `#2f6fde` in `:root` and `#5b8ff0` inside `@media (prefers-color-scheme: dark)`. Only the `h1` color and the `button` background use it. No other rule in the repo uses either old blue.

The repo has no CLAUDE.md, AGENTS.md, docs/ or .factory/ folder. Its README says to run `npm ci`, then `npm start` (http://127.0.0.1:4780) and `npm test`, and that pages are checked in a browser with playwright-core.

## The change: `play1`
- `public/styles.css`:
  - `--accent: #2f6fde` becomes `--accent: #0b7a6f`.
  - In the dark-mode media query, `--accent: #5b8ff0` becomes `--accent: #2a9d8f`.
  - Nothing else changes.
- No other file changes. `npm test` runs unchanged.

## Browser check (verification)
1. Run `npm ci`, then `npm start` in the background.
2. Run `grep -rniE '2f6fde|5b8ff0' public/`. It must find nothing, which shows no old blue is left anywhere on the page.
3. Run a one-off Node script that is not committed. It uses the repo's `playwright-core` and repeats these steps for `colorScheme: 'light'` and for `colorScheme: 'dark'`:
   - Open http://127.0.0.1:4780.
   - Click `getByRole('button', { name: 'Details' })`.
   - Wait until `getByText('12 recordings this week')` is visible.
   - Check that the computed `h1` color and the button's `backgroundColor` are `rgb(11, 122, 111)` in light mode and `rgb(42, 157, 143)` in dark mode.
   - Take a full-page screenshot.
4. Save the screenshots in the plan folder as `stories/da4922c0/screenshots/dashboard-light.png` and `dashboard-dark.png`, and link both from the implementation log.
5. Run `npm test`. It must pass.

### Starting the browser (pod rules)
- First, launch Chromium normally.
- If the launch fails with `No usable sandbox` or `Chromium sandboxing failed`, launch it again with `chromiumSandbox: false`.
- If the launch fails with `Executable doesn't exist`, start the pod's own Chromium by its path:
  - Pass it as `executablePath`. It sits under the install folder that `playwright install --dry-run chromium` prints.
  - The build's final message then suggests that the repo pin the pod's Playwright version. It names both versions: the repo's `playwright-core` 1.65.2, and the pod's version from `playwright --version`.
  - The pin itself is not changed.

## Decisions
- Only the existing `--accent` variable changes, so the heading and the Details button both turn teal. That covers "the page's accent color", because nothing else on the page uses the accent.
- The screenshots go in the plan folder, so they don't ship with the page.

## Left out
- No committed test: the story asks for a browser check, and the existing `npm test` is run as it is.
- The dark-mode background and text colors and the button's white text stay as they are. The story names only the accent color.
