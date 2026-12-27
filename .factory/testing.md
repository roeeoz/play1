# Testing

| Suite | In the session | After the session |
|---|---|---|
| The tests of what you changed | run them: `pytest tests/test_<module>.py` | with the suite |
| `pytest`, whole | no: about two minutes, most of it `test_end_to_end_slow.py` | the factory's test gate; CI |

<!-- halo:test-layers -->
```json
{
  "layers": [
    {"id": "unit", "command": "pytest", "runBy": "local", "timeoutMinutes": 10}
  ]
}
```
