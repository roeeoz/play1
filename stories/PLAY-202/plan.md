# PLAY-202 — hpf-S4: Neg() in mathx

## Context
The story asks for a new helper `Neg(a int) int` in the Go package `mathx`, returning `-a`, with a test in `mathx/mathx_test.go`. Acceptance is that `go test ./...` passes. This is a test story for the pe-harel-profile stack run (scenario S4).

What planning found:
- **Repo and branch.** The workspace has one checkout, `roeeoz/play1`, on the work branch `halo/feat/play-202-20261215-193029`. The platform set the target branch to `hpf/fixture-go-pw`. Both come from the platform's context, not from the story.
- **`mathx/mathx.go`.** It holds only `// Add returns a + b.` followed by `func Add(a, b int) int { return a + b }`, a one-line function.
- **`mathx/mathx_test.go`.** It holds only `TestAdd`: `if got := Add(2, 3); got != 5 { t.Fatalf("Add(2, 3) = %d, want 5", got) }`.
- **`go.mod`.** The module is `example.com/hpf`, on `go 1.24`. `go version` in the pod reports go1.24.2, so the acceptance command can run here.

## Changes
1. **`mathx/mathx.go`:** add the following after `Add`, in the same one-line style:
   ```go
   // Neg returns -a.
   func Neg(a int) int { return -a }
   ```
2. **`mathx/mathx_test.go`:** add `TestNeg` after `TestAdd`, in the same style as `TestAdd`. It loops over the cases `{3, -3}, {-4, 4}, {0, 0}`, calls `t.Fatalf("Neg(%d) = %d, want %d", in, got, want)` on a mismatch, and stops at the first failing case.

No other files change, and no dependencies are added.

## Decisions / assumptions
- **Overflow.** `Neg(math.MinInt)` wraps to `math.MinInt`, as Go integers do. The story says "returning -a", so the plan neither handles nor tests this case.

## Verification
- From the repo root, run `go test ./...`. It must pass, as the story's acceptance asks. It is also the `go` layer that the repo's `.factory/testing.md` declares for changes under `mathx/`.
- Nothing is installed. If `go` turns out to be unavailable in the build pod, the build ends with `environment: go`.
- The repo's CI gate (`pytest` over the Python package in `src/`) does not cover Go files, so the build doesn't run it locally. CI runs it on the merge request.
