# Testing

## Checking a change in a session

| Suite | In the session | After the session |
|---|---|---|
| The tests of what you changed (`pytest tests/test_<module>.py`) | run them | with the unit layer |
| The unit layer, whole (`pytest`) | no | the factory's test gate; CI |
| The modules layer (`python scripts/check_modules.py`) | no | the factory's test gate |

A whole suite run in the session just for regression is a duplicate: it takes
the turn's time and runs again afterwards. Its result is read there, and a
failure comes back as a fix.

<!-- halo:test-layers -->
```json
{
  "layers": [
    {"id": "unit", "command": "pytest", "runBy": "local", "timeoutSeconds": 600},
    {"id": "modules", "command": "python scripts/check_modules.py", "runBy": "local", "timeoutSeconds": 60}
  ]
}
```
