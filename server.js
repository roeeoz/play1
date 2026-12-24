const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");

const server = http.createServer((req, res) => {
  const file = req.url === "/styles.css" ? "styles.css" : "index.html";
  res.setHeader("content-type", file.endsWith(".css") ? "text/css" : "text/html; charset=utf-8");
  res.end(fs.readFileSync(path.join(__dirname, "public", file)));
});

if (require.main === module) server.listen(4780, "127.0.0.1", () => console.log("http://127.0.0.1:4780"));
module.exports = server;
