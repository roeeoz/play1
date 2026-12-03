import pytest

from todo.ops import TodoError, add_item, list_items, mark_done, parse_due, remove_item


class TestParseDue:
    @pytest.mark.parametrize("text", ["2026-12-05", "2028-02-29"])
    def test_accepts_valid_dates(self, text):
        assert parse_due(text) == text

    @pytest.mark.parametrize(
        "text",
        ["2026-02-30", "2026-13-01", "20261205", "12/05/2026", "", " 2026-12-05 ", "2027-02-29"],
    )
    def test_rejects_invalid_dates(self, text):
        with pytest.raises(TodoError) as exc:
            parse_due(text)
        assert str(exc.value) == f"invalid due date '{text}': expected YYYY-MM-DD"


class TestAddItem:
    def test_first_id_is_one_and_ids_are_sequential(self):
        items = []
        assert add_item(items, "a")["id"] == 1
        assert add_item(items, "b")["id"] == 2
        assert [item["id"] for item in items] == [1, 2]

    def test_new_item_shape(self):
        items = []
        item = add_item(items, "Buy milk")
        assert item == {"id": 1, "title": "Buy milk", "done": False, "due": None}
        assert items == [item]

    def test_id_is_max_plus_one_after_removing_a_middle_item(self):
        items = []
        for title in ("a", "b", "c"):
            add_item(items, title)
        remove_item(items, 2)
        assert add_item(items, "d")["id"] == 4

    def test_title_is_trimmed(self):
        assert add_item([], "  Buy milk \n")["title"] == "Buy milk"

    @pytest.mark.parametrize("title", ["", "   ", "\t\n"])
    def test_empty_title_is_rejected(self, title):
        items = []
        with pytest.raises(TodoError, match="title must not be empty"):
            add_item(items, title)
        assert items == []

    def test_due_is_stored(self):
        assert add_item([], "x", due="2026-12-05")["due"] == "2026-12-05"

    def test_bad_due_is_rejected_and_nothing_added(self):
        items = []
        with pytest.raises(TodoError):
            add_item(items, "x", due="2026-02-30")
        assert items == []

    @pytest.mark.parametrize("title", ["קניות לשבת", "café ☕"])
    def test_unicode_title_is_kept(self, title):
        assert add_item([], title)["title"] == title


class TestListItems:
    def test_empty(self):
        assert list_items([]) == []

    def test_sorted_by_id(self):
        items = [
            {"id": 3, "title": "c", "done": False, "due": None},
            {"id": 1, "title": "a", "done": True, "due": None},
        ]
        assert [item["id"] for item in list_items(items)] == [1, 3]

    def test_returns_copies(self):
        items = []
        add_item(items, "a")
        listed = list_items(items)
        listed[0]["title"] = "changed"
        listed.clear()
        assert items == [{"id": 1, "title": "a", "done": False, "due": None}]


class TestMarkDone:
    def test_marks_item_done(self):
        items = []
        add_item(items, "a")
        add_item(items, "b")
        item = mark_done(items, 2)
        assert item["done"] is True
        assert items[1]["done"] is True
        assert items[0]["done"] is False

    def test_already_done_is_not_an_error(self):
        items = []
        add_item(items, "a")
        mark_done(items, 1)
        before = [dict(item) for item in items]
        assert mark_done(items, 1)["done"] is True
        assert items == before

    def test_unknown_id(self):
        items = []
        add_item(items, "a")
        with pytest.raises(TodoError, match="^no item with id 7$"):
            mark_done(items, 7)


class TestRemoveItem:
    def test_removes_and_returns_item(self):
        items = []
        add_item(items, "a")
        add_item(items, "b")
        removed = remove_item(items, 1)
        assert removed["title"] == "a"
        assert [item["id"] for item in items] == [2]

    def test_unknown_id(self):
        items = []
        with pytest.raises(TodoError, match="^no item with id 1$"):
            remove_item(items, 1)
