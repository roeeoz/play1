import json

import pytest

from todo.ops import TodoError
from todo.store import load, save

ITEMS = [
    {"id": 1, "title": "Buy milk", "done": False, "due": "2026-12-05"},
    {"id": 2, "title": "להתקשר לעדה", "done": True, "due": None},
]


@pytest.fixture(autouse=True)
def in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def test_missing_file_loads_empty_and_is_not_created(tmp_path):
    assert load("todo.json") == []
    assert not (tmp_path / "todo.json").exists()


def test_round_trip_with_unicode():
    save("todo.json", ITEMS)
    assert load("todo.json") == ITEMS


def test_saved_file_is_valid_json_with_trailing_newline(tmp_path):
    save("todo.json", ITEMS)
    text = (tmp_path / "todo.json").read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert json.loads(text) == ITEMS
    assert "להתקשר לעדה" in text  # ensure_ascii=False


def test_save_leaves_no_temp_file(tmp_path):
    save("todo.json", ITEMS)
    save("todo.json", ITEMS[:1])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["todo.json"]


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "",
        '{"id": 1}',
        "null",
        '[{"id": 1, "title": "a", "done": false}]',
        '[{"id": "1", "title": "a", "done": false, "due": null}]',
        '[{"id": true, "title": "a", "done": false, "due": null}]',
        '[{"id": 1, "title": 5, "done": false, "due": null}]',
        '[{"id": 1, "title": "a", "done": "no", "due": null}]',
        '[{"id": 1, "title": "a", "done": false, "due": 20261205}]',
        "[1]",
    ],
)
def test_invalid_file_is_rejected(tmp_path, content):
    (tmp_path / "todo.json").write_text(content, encoding="utf-8")
    with pytest.raises(TodoError, match="^todo.json is not a valid to-do file$"):
        load("todo.json")


def test_directory_named_todo_json_cannot_be_read(tmp_path):
    (tmp_path / "todo.json").mkdir()
    with pytest.raises(TodoError, match="^cannot read todo.json: "):
        load("todo.json")


def test_directory_named_todo_json_cannot_be_written(tmp_path):
    (tmp_path / "todo.json").mkdir()
    with pytest.raises(TodoError, match="^cannot write todo.json: "):
        save("todo.json", ITEMS)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["todo.json"]
