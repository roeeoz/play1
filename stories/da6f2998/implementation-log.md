# Implementation log — da6f2998: Node web app with a single Hello World page

## What was done
- Added `web-hello/package.json` (`private`, `type: module`, `start: node server.js`).
- Added `web-hello/server.js`: a `node:http` server that answers every request with 200
  `text/html; charset=utf-8` and a minimal page (`<title>Hello World</title>`, `<h1>Hello, World!</h1>`).
  Listens on `PORT` (default 3000).
- Node built-ins only: no dependencies, no install, no lockfile.

Built as the plan says. As the plan states on purpose ("go quick", not to be merged):
no automated test and no CI change.

## Verification
- `node --check web-hello/server.js`: OK.
- From `web-hello/`: `PORT=3123 npm start`, then `curl -i localhost:3123/` returned `HTTP/1.1 200 OK`,
  `Content-Type: text/html; charset=utf-8` and the Hello World HTML. Server log: `Listening on http://localhost:3123`.
  Server stopped afterwards; a second curl confirmed nothing was listening.

## How to run
```
cd web-hello && npm start   # http://localhost:3000
```
