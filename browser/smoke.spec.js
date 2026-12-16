const { test, expect } = require('@playwright/test');

test('the pinned Chromium renders a page', async ({ page }) => {
  await page.setContent('<h1>mathx: Add, Mul</h1>');
  await expect(page.locator('h1')).toHaveText('mathx: Add, Mul');
});
