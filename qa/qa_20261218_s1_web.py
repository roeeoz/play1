"""QA-20261218-S1: a tiny greeting web page, standard library only.

Run: ``PORT=8000 python3 qa/qa_20261218_s1_web.py`` (PORT defaults to 8000).
"""

import http.server
import os
import pathlib

GREETING = "Hello from QA-20261218-S1"
S3_GREETING_PATH = pathlib.Path(__file__).resolve().parent / "20261223-s3" / "greeting.txt"


def render_page() -> str:
    """Return the HTML page with the greeting."""
    s3_line = S3_GREETING_PATH.read_text(encoding="utf-8").strip()
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        "<title>QA-20261218-S1</title>\n"
        "</head>\n"
        "<body>\n"
        f"<h1>{GREETING}</h1>\n"
        "<p>Served from the story preview</p>\n"
        f'<p id="s3-line" class="qa-line">{s3_line}</p>\n'
        "</body>\n"
        "</html>\n"
    )


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = render_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    with http.server.HTTPServer(("", port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
