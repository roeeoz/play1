import http.server
import importlib.util
import pathlib
import threading
import urllib.request

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "qa" / "qa_20261218_s1_web.py"
GREETING = "Hello from QA-20261218-S1"


def load_module():
    spec = importlib.util.spec_from_file_location("qa_20261218_s1_web", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_render_page_contains_greeting():
    assert GREETING in load_module().render_page()


def test_get_root_returns_200_with_greeting():
    module = load_module()
    server = http.server.HTTPServer(("127.0.0.1", 0), module.Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as response:
            body = response.read().decode("utf-8")
            assert response.status == 200
            assert response.headers["Content-Type"].startswith("text/html")
            assert int(response.headers["Content-Length"]) == len(body.encode("utf-8"))
        assert GREETING in body
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
