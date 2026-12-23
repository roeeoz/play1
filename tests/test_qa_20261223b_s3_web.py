import importlib.util
import os
import pathlib
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SERVE_PATH = REPO_ROOT / "qa" / "20261223b-s3" / "serve.py"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="module")
def base_url():
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [sys.executable, str(SERVE_PATH)],
        env={**os.environ, "PORT": str(port)},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.monotonic() + 10
        while True:
            if proc.poll() is not None:
                pytest.fail(f"serve.py exited early: {proc.stderr.read().decode()}")
            try:
                with urllib.request.urlopen(f"{url}/", timeout=1):
                    break
            except (urllib.error.URLError, ConnectionError, OSError):
                if time.monotonic() >= deadline:
                    proc.kill()
                    pytest.fail(f"serve.py did not answer within 10 s: {proc.stderr.read().decode()}")
                time.sleep(0.1)
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        proc.stderr.close()


def test_root_shows_heading_and_line(base_url):
    with urllib.request.urlopen(f"{base_url}/", timeout=5) as response:
        assert response.status == 200
        body = response.read().decode("utf-8")
    assert "<title>Shop hours</title>" in body
    assert "<h1>QA-20261223B-S3 shop hours</h1>" in body
    assert "Open 9 to 18" in body
    assert "background-color: lightyellow" in body
    assert "h1 { color: darkgreen; }" in body


def test_other_path_answers_404(base_url):
    with pytest.raises(urllib.error.HTTPError) as excinfo:
        urllib.request.urlopen(f"{base_url}/nope", timeout=5)
    err = excinfo.value
    assert err.code == 404
    assert err.read().decode() == "No such page"


def test_query_string_on_root_serves_the_page(base_url):
    with urllib.request.urlopen(f"{base_url}/?x=1", timeout=5) as response:
        assert response.status == 200
        body = response.read().decode("utf-8")
    assert "<h1>QA-20261223B-S3 shop hours</h1>" in body


def load_module():
    spec = importlib.util.spec_from_file_location("qa_20261223b_s3_serve", SERVE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_main_binds_localhost_on_port_env_default_8023(monkeypatch):
    module = load_module()
    calls = []

    class FakeServer:
        def __init__(self, address, handler):
            calls.append((address, handler))

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def serve_forever(self):
            pass

    monkeypatch.setattr(module.http.server, "HTTPServer", FakeServer)

    monkeypatch.setenv("PORT", "8123")
    module.main()
    monkeypatch.delenv("PORT", raising=False)
    module.main()

    assert calls == [
        (("127.0.0.1", 8123), module.Handler),
        (("127.0.0.1", 8023), module.Handler),
    ]
