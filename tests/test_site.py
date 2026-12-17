"""The greeting page, started as a person would see it: on port 5173."""

import pathlib
import subprocess
import sys
import time
import urllib.request

SITE = pathlib.Path(__file__).parent.parent / "site"


def test_the_page_shows_the_greeting():
    server = subprocess.Popen([sys.executable, str(SITE / "server.py"), "5173"])
    try:
        for _ in range(50):
            try:
                page = urllib.request.urlopen("http://127.0.0.1:5173/", timeout=1).read().decode()
                break
            except OSError:
                time.sleep(0.1)
        assert server.poll() is None, "port 5173 is taken: another server answered"
        assert f"<h1>{(SITE / 'greeting.txt').read_text().strip()}</h1>" in page
    finally:
        server.terminate()
        server.wait()
