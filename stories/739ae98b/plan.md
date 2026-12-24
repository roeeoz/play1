# Plan: teal theme color on the dashboard page

## Context
The dashboard's accent color is blue today. The story changes it to teal (`#0b7a6f` in light mode, `#2a9d8f` in dark mode) and asks for a check in a browser: click **Details** so its text shows, then screenshot that in light and dark mode.

What the code shows (read in the checkout):
- `public/styles.css` is the only stylesheet. Its one accent source is `--accent`, used by `h1` and `button`. It sets `:root { --accent: #2f6fde; }`, and dark mode is applied only by `@media (prefers-color-scheme: dark) { :root { --accent: #5b8ff0; } body { … } }`. The page has no theme class, script or stored setting.
- `public/index.html` has `<button id="toggle">Details</button>`, which toggles `hidden` on `<p id="details" hidden>12 recordings this week</p>`.

## The change: `play1`
- `public/styles.css`: change `--accent: #2f6fde` to `#0b7a6f`, and in the dark media block change `--accent: #5b8ff0` to `#2a9d8f`. Nothing else changes.

That is the only file the build changes in the repo.

## Browser check (the story's verification)
- Set up as the README says: `npm ci` in `/workspace/play1-79db628f23`, then `npm start` (serves http://127.0.0.1:4780).
- Put a one-off script outside the repo, e.g. `/tmp/shots/shoot.js`. It loads the repo's copy by absolute path: `require('/workspace/play1-79db628f23/node_modules/playwright-core')`. Install no other copy.
- For each `colorScheme` of `light` and `dark`, the script opens a context with `newContext({ colorScheme })`, loads the page, clicks `#toggle`, waits for `#details` to be visible, and takes a full-page screenshot: `/tmp/shots/dashboard-light.png` and `/tmp/shots/dashboard-dark.png`.
- Browser: launch with the default first. If it fails with `Executable doesn't exist`, which is expected because the repo pins `playwright-core` 1.65.2 and the pod's Playwright is 1.65.0-beta, launch with `executablePath` set to the pod's Chromium. Find that folder with `playwright install --dry-run chromium` (today it is `/ms-playwright/chromium-1254/chrome-linux-arm64/chrome`).
- Look at both images. The heading and button should be teal, the "12 recordings this week" text visible, and the dark one on the dark background (`#14161a`).
- Record the result in the implementation log. The final message also suggests that the repo pin the pod's Playwright version (`playwright --version`), naming both versions: the repo's `playwright-core` 1.65.2 and the pod's 1.65.0-beta. Leave the pin as it is.

## Left out
- No repo test is added. The story asks for a browser check, not a test.
- The screenshots are not committed. The story asks for them to be taken, not added to the repo, so they are reported in the log and the final message.
- No other colors change, including the contrast of white button text on `#2a9d8f`, because the story sets the values.
