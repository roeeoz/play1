"""Load and save the to-do list as a JSON file."""

from __future__ import annotations

import json
import os
import tempfile

from todo.ops import TodoError

DEFAULT_PATH = "todo.json"


def _valid_item(item: object) -> bool:
    return (
        isinstance(item, dict)
        # bool is a subclass of int, so rule it out explicitly for the id.
        and type(item.get("id")) is int
        and isinstance(item.get("title"), str)
        and isinstance(item.get("done"), bool)
        and "due" in item
        and (item["due"] is None or isinstance(item["due"], str))
    )


def load(path: str = DEFAULT_PATH) -> list[dict]:
    """Return the items in *path*; a missing file is an empty list."""
    name = os.path.basename(path)
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError) as exc:
        raise TodoError(f"cannot read {name}: {_reason(exc)}") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, list) or not all(_valid_item(item) for item in data):
        raise TodoError(f"{name} is not a valid to-do file")
    return data


def save(path: str, items: list[dict]) -> None:
    """Write *items* to *path* atomically (temp file in the same directory + os.replace)."""
    name = os.path.basename(path)
    directory = os.path.dirname(os.path.abspath(path))
    text = json.dumps(items, indent=2, ensure_ascii=False) + "\n"
    tmp_path = None
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".todo-", suffix=".tmp", dir=directory)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp_path, path)
        tmp_path = None
    except OSError as exc:
        raise TodoError(f"cannot write {name}: {_reason(exc)}") from None
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def _reason(exc: Exception) -> str:
    if isinstance(exc, OSError) and exc.strerror:
        return exc.strerror
    return str(exc)
