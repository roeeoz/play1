const test = require('node:test');
const assert = require('node:assert');
const { farewell } = require('./farewell');

test('farewell says goodbye to Ada', () => {
  assert.strictEqual(farewell('Ada'), 'Goodbye, Ada!');
});

test('farewell interpolates the given name', () => {
  assert.strictEqual(farewell('Grace Hopper'), 'Goodbye, Grace Hopper!');
});
