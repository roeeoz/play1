"""The greeting page: one page that shows what greeting.txt says, read once at start."""

import http.server
import pathlib
import sys

GREETING = (pathlib.Path(__file__).parent / "greeting.txt").read_text(encoding="utf-8").strip()


class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = f"<!doctype html><title>Greeting</title><h1>{GREETING}</h1>".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 5173), Page).serve_forever()
