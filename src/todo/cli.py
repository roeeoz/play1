"""Command-line interface: ``python -m todo [--json] {add,list,done,remove} ...``."""

from __future__ import annotations

import argparse
import json
import sys

from todo.ops import TodoError, add_item, list_items, mark_done, remove_item
from todo.store import DEFAULT_PATH, load, save

# Keep at or under 76 characters so argparse prints it on one line at 80 columns.
_DESCRIPTION = "Keep a to-do list in ./todo.json: add, list, done and remove items."

_EPILOG = """\
examples:
  python -m todo add "Buy milk" --due 2026-12-05
  python -m todo list
  python -m todo done 1
  python -m todo remove 1
  python -m todo --json list

Items are kept in todo.json in the current directory.
Exit codes: 0 on success, 2 on any error."""


def _positive_id(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"invalid id '{text}': expected a positive integer")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m todo",
        description=_DESCRIPTION,
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    commands = parser.add_subparsers(dest="command", metavar="{add,list,done,remove}")
    commands.required = True

    add = commands.add_parser("add", help="add an item", description="Add an item.")
    add.add_argument("title", help="the item's text (quote it if it has spaces)")
    add.add_argument("--due", metavar="YYYY-MM-DD", help="the item's due date")

    commands.add_parser("list", help="list all items", description="List all items.")

    done = commands.add_parser("done", help="mark an item done", description="Mark an item done.")
    done.add_argument("id", type=_positive_id, help="the item's id")

    remove = commands.add_parser("remove", help="remove an item", description="Remove an item.")
    remove.add_argument("id", type=_positive_id, help="the item's id")
    return parser


def _due_suffix(item: dict) -> str:
    return f" (due {item['due']})" if item["due"] else ""


def _run(args: argparse.Namespace) -> object:
    """Run the command; return the JSON result and print the text output if not --json."""
    items = load(DEFAULT_PATH)
    if args.command == "list":
        result = list_items(items)
        if not args.json:
            if not result:
                print("No items.")
            for item in result:
                mark = "x" if item["done"] else " "
                due = f"  (due {item['due']})" if item["due"] else ""
                print(f"[{mark}] {item['id']}  {item['title']}{due}")
        return result

    if args.command == "add":
        item = add_item(items, args.title, args.due)
        text = f"Added {item['id']}: {item['title']}{_due_suffix(item)}"
    elif args.command == "done":
        already = any(i["id"] == args.id and i["done"] for i in items)
        item = mark_done(items, args.id)
        text = f"{'Already done' if already else 'Done'} {item['id']}: {item['title']}"
    else:
        item = remove_item(items, args.id)
        text = f"Removed {item['id']}: {item['title']}"
    save(DEFAULT_PATH, items)
    if not args.json:
        print(text)
    return item


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = _run(args)
    except TodoError as exc:
        if args.json:
            print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        else:
            print(f"todo: error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    return 0
