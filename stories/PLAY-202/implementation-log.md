# PLAY-202 — implementation log

## What changed
- `mathx/mathx.go`: added `Neg(a int) int`, returning `-a`, as a one-line function after `Add` (same style).
- `mathx/mathx_test.go`: added `TestNeg`, a table over `{3, -3}, {-4, 4}, {0, 0}` that calls `t.Fatalf` on the first mismatch.

No other files changed and no dependencies were added. The change follows the plan with no departures.

## Build notes
- The first build turn was killed (exit 137) while running `gofmt`/`go vet`/`go test` in one command, before it committed anything, so its edits were lost. This turn committed the change first, then ran the Go tools one at a time with `GOMAXPROCS=2` and `-p=1`. Everything passed.

## What was run
- `gofmt -l mathx`: listed no files.
- `go vet ./...`: clean.
- `go test ./...`: `ok example.com/hpf/mathx` (the story's acceptance, and the repo's `go` layer in `.factory/testing.md`).
- `go test -count=1 -run TestNeg -v ./mathx`: `--- PASS: TestNeg`.

## Not verified here
- The repo's `pytest` gate (Python package in `src/`) doesn't cover Go files and wasn't run locally. CI runs it on the merge request.
- As the plan says, `Neg(math.MinInt)` wraps to `math.MinInt` (normal Go integer overflow). It is not handled or tested.

## Continuation turn
- The platform restarted the build with no note. The branch already held commit `0f2064c` (the `Neg` change). I re-ran `go test -count=1 ./...` at that commit and it passed (`ok example.com/hpf/mathx`). Nothing else needed doing, so the code is unchanged.
