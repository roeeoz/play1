const test = require('node:test');
const assert = require('node:assert');
const { greet } = require('./greet');

test('greet returns "Hello, <name>!"', () => {
  assert.strictEqual(greet('Ada'), 'Hello, Ada!');
  assert.strictEqual(greet('Grace'), 'Hello, Grace!');
});
