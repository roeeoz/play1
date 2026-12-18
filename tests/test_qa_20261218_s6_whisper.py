import importlib.util
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "qa" / "qa_20261218_s6_whisper.py"


def load_module():
    spec = importlib.util.spec_from_file_location("qa_20261218_s6_whisper", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_whisper_hi():
    assert load_module().whisper("HI") == "hi..."
