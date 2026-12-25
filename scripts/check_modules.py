"""Fail when a module of src/testbed_utils has no line in docs/modules.md."""
import pathlib
import sys

listed = pathlib.Path("docs/modules.md").read_text()
missing = [p.stem for p in sorted(pathlib.Path("src/testbed_utils").glob("*.py"))
           if p.stem != "__init__" and f"- `{p.stem}`" not in listed]
if missing:
    sys.exit(f"docs/modules.md has no line for: {', '.join(missing)}")
print("every module is listed")
