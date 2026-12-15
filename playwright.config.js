// One Chromium project over browser/*.spec.js: proves the pinned Chromium launches.
module.exports = {
  testDir: 'browser',
  projects: [{ name: 'chromium', use: { browserName: 'chromium' } }],
};
