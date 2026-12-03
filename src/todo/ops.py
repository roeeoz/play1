"""The to-do operations: pure functions on a list of item dicts."""

from __future__ import annotations

import re
from datetime import date

_DUE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class TodoError(Exception):
    """An error the tool reports to the user (exit code 2)."""


def parse_due(text: str) -> str:
    """Return *text* if it is a real calendar date written as YYYY-MM-DD."""
    message = f"invalid due date '{text}': expected YYYY-MM-DD"
    # The regex keeps out forms that date.fromisoformat accepts on 3.11+ (e.g. 20261205).
    if not _DUE_RE.fullmatch(text):
        raise TodoError(message)
    try:
        date.fromisoformat(text)
    except ValueError:
        raise TodoError(message) from None
    return text


def _find(items: list[dict], item_id: int) -> dict:
    for item in items:
        if item["id"] == item_id:
            return item
    raise TodoError(f"no item with id {item_id}")


def add_item(items: list[dict], title: str, due: str | None = None) -> dict:
    """Append a new, not-done item to *items* and return it."""
    title = title.strip()
    if not title:
        raise TodoError("title must not be empty")
    if due is not None:
        due = parse_due(due)
    new_id = max((item["id"] for item in items), default=0) + 1
    item = {"id": new_id, "title": title, "done": False, "due": due}
    items.append(item)
    return item


def list_items(items: list[dict]) -> list[dict]:
    """Return copies of every item, sorted by id."""
    return [dict(item) for item in sorted(items, key=lambda item: item["id"])]


def mark_done(items: list[dict], item_id: int) -> dict:
    """Mark the item with *item_id* done and return it. Already done is not an error."""
    item = _find(items, item_id)
    item["done"] = True
    return item


def remove_item(items: list[dict], item_id: int) -> dict:
    """Remove the item with *item_id* from *items* and return it."""
    item = _find(items, item_id)
    items.remove(item)
    return item
