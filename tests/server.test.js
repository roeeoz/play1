const test = require("node:test");
const assert = require("node:assert");
const server = require("../server.js");

test("the dashboard page answers", async () => {
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const res = await fetch(`http://127.0.0.1:${server.address().port}/`);
  assert.match(await res.text(), /<h1>Dashboard<\/h1>/);
  server.close();
});
