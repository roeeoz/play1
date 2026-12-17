# Plan: Node web app with a single "Hello World" page

## Context
Story: "web app (node) with a single hello world page — won't be merged, just for testing - go quick".
`roeeoz/play1` is a Python testbed whose CI (`.github/workflows/ci.yml`) runs only `pytest` and a
`CI_FAIL` marker check. I checked the checkout: the repo has no `package.json` and no `web-hello/`
folder. The pod has Node v22.23.4 and npm 10.9.9. The app uses only Node built-ins, so it needs no
install and no lockfile.

## Approach
Create a new folder `web-hello/` with two files:
- `web-hello/package.json`: `name: "web-hello"`, `private: true`, `type: "module"`, and the script
  `start: "node server.js"`.
- `web-hello/server.js`: uses `node:http` to answer every request with 200
  `text/html; charset=utf-8` and a minimal page (`<title>Hello World</title>`,
  `<h1>Hello, World!</h1>`). It listens on `process.env.PORT || 3000` and logs the URL.

Departure from the story's repo gate, on purpose: no automated test and no change to CI. The story
says "go quick" and the app won't be merged.

## Verification
From `web-hello/`, run `PORT=3123 npm start &`. Then `curl -i localhost:3123/` should return 200
with the Hello World HTML. Stop the server.
