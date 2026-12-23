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
    assert "Open 9 to 17" in body


def test_other_path_answers_404(base_url):
    with pytest.raises(urllib.error.HTTPError) as excinfo:
        urllib.request.urlopen(f"{base_url}/nope", timeout=5)
    err = excinfo.value
    assert err.code == 404
    assert err.read().decode() == "No such page"
