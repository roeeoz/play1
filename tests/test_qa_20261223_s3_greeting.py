import importlib.util
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "qa" / "qa_20261218_s1_web.py"
S3_LINE = '<p id="s3-line" class="qa-line">Hello from QA-20261223-S3, round two</p>'


def load_module():
    spec = importlib.util.spec_from_file_location("qa_20261218_s1_web", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_s3_line_is_read_from_file_under_existing_paragraph(monkeypatch, tmp_path):
    module = load_module()
    assert f"<p>Served from the story preview</p>\n{S3_LINE}" in module.render_page()

    tmp_file = tmp_path / "greeting.txt"
    tmp_file.write_text("Temp line\n", encoding="utf-8")
    monkeypatch.setattr(module, "S3_GREETING_PATH", tmp_file)
    page = module.render_page()
    assert '<p id="s3-line" class="qa-line">Temp line</p>' in page
    assert S3_LINE not in page
