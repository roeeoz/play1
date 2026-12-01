# SCRUM-137 — Guestbook status endpoint (version, uptime, request counters)

## Context

Operators of play1's Guestbook service (`src/guestbook/`, Flask) can only tell it
is alive by reading logs. Epic SCRUM-136 (PRD R1–R4, R7–R9) adds one JSON status
endpoint reporting build version, uptime since start and request counters, plus
its README documentation. No HTML page, no health verdict, no persistence, no
auth, no new dependency. Existing `POST`/`GET /api/guestbook/entries` behaviour
must not change (R8 / RK3).

Repo facts this plan relies on:
- `src/guestbook/app.py` — `create_app(db_path=None)` factory; `main()` runs it.
  All state is per-app (a fresh `create_app` = a service restart).
- `src/testbed_utils/__init__.py` — `__version__` read from distribution metadata,
  fallback `"0+unknown"`; `play1 --version` prints exactly this
  (`src/testbed_utils/play1_cli.py`). Same distribution (`testbed-utils`) as
  `guestbook`, so importing it adds no dependency.
- `tests/test_play1_cli.py::test_version_written_only_in_pyproject` forbids the
  literal `0.1.0` in any `src/**/*.py` — reuse `testbed_utils.__version__`.
- Gate: `pip install -e ".[test]" && pytest` (`.factory/testing.md`); no linter.
  Layout gate: Python in `src/`, tests in `tests/`.

## Design

### Endpoint: `GET /api/guestbook/status`
Under the Guestbook API prefix, no auth (same as the other routes). 200, JSON:

```json
{
  "version": "0.1.0",
  "uptime_seconds": 42.517,
  "requests": {"total": 7, "success": 5, "client_error": 2, "server_error": 0}
}
```

- `version` — `testbed_utils.__version__` (identical to `play1 --version`;
  `"0+unknown"` when not installed). `import testbed_utils` and read
  `testbed_utils.__version__` in the view, so there is one version source.
- `uptime_seconds` — float, `round(clock() - started_at, 3)`, where
  `started_at = clock()` is taken in `create_app`. Fractional so it visibly grows
  between quick repeated calls (AC3).
- `requests` — counts every request the app answered since `create_app`,
  bucketed by final status code: `< 400` → `success`, `400–499` →
  `client_error`, `>= 500` → `server_error`; `total` is their sum. Includes
  404/405 on unknown paths and the status call itself (AC6).
- Nothing else in the body: no entries, authors, messages (AC8).

### Implementation in `src/guestbook/app.py`
1. Add a small private `_RequestCounters` class (in `app.py`, or a new
   `src/guestbook/status.py` if it reads cleaner): `threading.Lock`, four ints,
   `record(status_code)` and `snapshot() -> dict`. Lock is needed — the dev
   server is threaded (existing `test_concurrent_creates_are_safe` pattern).
2. `create_app(db_path=None, *, clock=time.monotonic)` — keyword-only `clock`
   for deterministic tests; existing callers unaffected. Store `started_at`
   and a counters instance in the closure (per app → resets on restart, AC4).
3. `@app.after_request` hook: unless `g` marks the request as already counted,
   `counters.record(response.status_code)`; return the response **unchanged**
   (no headers/body touched → R8). Flask runs `after_request` for the 500
   response generated from an unhandled exception when not in testing/debug
   propagation mode, so server errors are counted.
4. Status view: `counters.record(200)`, set `g.status_counted = True`, then
   build the body from `snapshot()` — so the response already includes itself
   and totals stay consistent (`total == success + client_error + server_error`).
5. Do not touch the entries views, `storage.py`, `validation.py` or
   `pyproject.toml` (AC9, AC11).
6. Update the `src/guestbook/__init__.py` docstring ("two endpoints" → mention
   the status endpoint).

### README (`README.md`, `## Guestbook API`)
Add `### GET /api/guestbook/status` after the `GET /api/guestbook/entries`
section: curl example, sample response, a field table/list (`version`,
`uptime_seconds`, `requests.total/success/client_error/server_error` with the
status-code buckets), note that the status call itself is counted, that no auth
is needed and no message content is returned, and the sentence that uptime and
counters are counted from the last start and reset on restart (AC10, RK2).
Adjust the intro line if it says the API has only the entries endpoints.

## Tests — new `tests/test_guestbook_status.py`
Fixtures like `tests/test_guestbook_api.py` (tmp db, `create_app`, test_client);
a fake clock (mutable list/callable) passed via `clock=`.

- Shape: 200, `application/json`, exact key sets top-level and `requests`;
  values typed (str, float/int ≥ 0, ints) — AC1, AC8.
- Version equals `testbed_utils.__version__` and
  `importlib.metadata.version("testbed-utils")` — AC2.
- Fallback: subprocess (pattern of `test_fallback_when_not_installed`) patching
  `importlib.metadata.version` to raise, then `create_app(tmp)` + GET status,
  print `version` → `0+unknown`, exit 0 — AC2.
- Uptime: fake clock 100.0 at create → status 0.0; advance 2.5 → 2.5; grows
  again on next call — AC3. With real clock, two calls are non-decreasing.
- Restart: new `create_app` on the same db after traffic → uptime 0, all
  counters back to only the status call itself (total 1, success 1) — AC4.
- First status call reports `total 1, success 1`; second reports 2 — AC6.
- Successful POST → total +1, success +1; GET entries → success +1;
  invalid JSON POST and validation-error POST → client_error +1 each;
  unknown path 404 → client_error +1 — AC5.
- Server error: monkeypatch `guestbook.app.list_entries` to raise → GET entries
  returns 500 and `server_error` +1.
- No credentials needed: plain GET without headers returns 200 — AC7.
- Body never contains a posted author/message string — AC8.
- Concurrency: 20 threaded requests → `total` exact (lock).
- R8: existing `tests/test_guestbook_api.py` stays unmodified and must pass;
  add one test that POST/GET entries response bodies, status codes and headers
  keys are what they were (e.g. POST still 201 with `ENTRY_KEYS`, GET still a
  bare array) on an app that has served status calls.

## Verification
1. `pip install -e ".[test]" && pytest` — full suite green, including the
   unchanged `tests/test_guestbook_api.py` and `tests/test_play1_cli.py`
   (literal-version guard).
2. Manual: `GUESTBOOK_DB_PATH=/tmp/gb.sqlite3 guestbook &`, then
   `curl -s http://127.0.0.1:5000/api/guestbook/status`; POST an entry, post
   `not json`, call status again and see counters move; compare `version` with
   `play1 --version`; restart and see zeros/uptime reset.
3. `git diff main -- pyproject.toml` is empty (no new dependency).

## Build notes
- Commit on `halo/feat/scrum-137-20261201-115203` with the `SCRUM-137` key in
  the message; keep `stories/SCRUM-137/implementation-log.md` per the factory.
- Out of scope: HTML page, health verdict/thresholds, persistence, auth,
  system metrics, qa/ script.
