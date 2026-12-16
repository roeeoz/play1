// `npm test` runs this first (package.json `pretest`): it installs the Chromium
// this repository's Playwright pins, and does nothing when that is there.
// PLAYWRIGHT_DOWNLOAD_HOST names a mirror where Playwright's CDN cannot be
// reached. With PLAYWRIGHT_CHROMIUM_EXECUTABLE the suite launches that browser
// instead (playwright.config.ts), so there is nothing to install.
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

if (!process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE) {
  const cli = createRequire(import.meta.url).resolve('@playwright/test/cli');
  const { status } = spawnSync(process.execPath, [cli, 'install', 'chromium'], { stdio: 'inherit' });
  process.exit(status ?? 1);
}
