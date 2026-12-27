---
name: finish-change
description: Use at the end of every code change, before you commit it or say it is done. Reviews the whole diff and runs the full test suite.
---

# Finish a change

1. Review: start a separate reviewer agent over the whole diff (correctness, tests, docs) and fix what it finds.
2. Test: run the full test suite, `pytest`, and fix until it is green.
3. Commit only when both are clean.
