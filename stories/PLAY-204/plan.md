# PLAY-204 — fix1-S2: `Mul()` in mathx (setup happy path)

## Context
Test story for the pe-harel-profile stack run (scenario S2). Add `Mul(a, b int) int` to the Go package `mathx` (`go.mod`, Go 1.24, module `example.com/hpf`) with a table test, and update the browser smoke spec to render and assert `<h1>mathx: Add, Mul</h1>`. Acceptance: `go test ./...` passes.

Target branch `hpf/fixture-go-pw` comes from the platform's story context (the branch this work branch was cut from), not from the story text.

## Changes (repo `play1-79db628f23`)
Verified state at planning time: `mathx/mathx.go` holds only `Add` (`func Add(a, b int) int { return a + b }`); `mathx/mathx_test.go` exists with a single non-table `TestAdd`; `browser/smoke.spec.js` renders `<h1>mathx</h1>` and asserts `mathx`.

1. `mathx/mathx.go` — add, following the `Add` style:
   ```go
   // Mul returns a * b.
   func Mul(a, b int) int { return a * b }
   ```
2. `mathx/mathx_test.go` — add `TestMul` as a table test (`[]struct{ name string; a, b, want int }`, `t.Run` per case): `2*3=6`, zero (`0*5=0`), identity (`1*7=7`), one negative (`-4*3=-12`), both negative (`-2*-3=6`). Leave `TestAdd` unchanged: the story asks for Mul's table test only; minimal diff.
3. `browser/smoke.spec.js` — `setContent('<h1>mathx: Add, Mul</h1>')` and `toHaveText('mathx: Add, Mul')`. Keep the test name.

No other files. No dependency, CI or `.factory/` change. No docs update: a repo-wide search finds no document listing `mathx`'s functions (README has none; `.factory/testing.md` names the package only, not its API).

## Verification
1. **Go (acceptance):** `go version` must report go1.24.x (installed by the project setup `.factory/setup.sh` → `setup-go.sh`; go1.24.2 was present at planning). Then `go test ./...` and `go test -v ./mathx` (TestMul subtests listed and passing). If Go is missing or the wrong version, do not install one by other means: stop and end the turn with `environment: Go 1.24 toolchain (from .factory/setup.sh)`.
2. **Browser spec (changed, so run it once):** `npm ci` then `npm test` (its `pretest`, `scripts/test-browser.mjs`, installs the pinned Chromium for `@playwright/test` 1.61.1). `.factory/testing.md` declares this layer extensive and run on request; the story editing the spec is that request. It must pass. If `npm ci` or the Chromium install fails, do not work around it (no other browser, mirror or proxy): record that in the implementation log and end the turn with `environment: <what is missing>`.
3. Record each command's outcome in the implementation log. No claim is made about pytest or MR CI; this change touches no Python.

## Assumptions / decisions
- Integer overflow uses Go's native wraparound; no special handling (matches `Add`).
