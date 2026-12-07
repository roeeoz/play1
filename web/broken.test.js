const test = require('node:test');
const assert = require('node:assert');

// QA-20261207B-S2 pre-existing failure: this test fails on purpose on the base branch.
test('pre-existing failure', () => {
  assert.equal(1, 2);
});
