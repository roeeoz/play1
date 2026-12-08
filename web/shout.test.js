const test = require('node:test');
const assert = require('node:assert');
const { shout } = require('./shout');

test('shout upper-cases the text and appends !', () => {
  assert.equal(shout('hello'), 'HELLO!');
});
