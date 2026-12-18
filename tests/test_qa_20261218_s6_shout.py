import importlib.util
import pathlib

MODULE_PATH = pathlib.Path(__file__).resolve().parent.parent / "qa" / "qa_20261218_s6_shout.py"
_spec = importlib.util.spec_from_file_location("qa_20261218_s6_shout", MODULE_PATH)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
shout = _module.shout


def test_shout_hi():
    assert shout("hi") == "HI!"
