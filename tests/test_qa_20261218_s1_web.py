import importlib.util
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "qa" / "qa_20261218_s1_web.py"


def load_module():
    spec = importlib.util.spec_from_file_location("qa_20261218_s1_web", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_render_page_contains_greeting():
    assert "Hello from QA-20261218-S1" in load_module().render_page()
