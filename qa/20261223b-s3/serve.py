"""QA-20261223B-S3: a tiny shop-hours web page, standard library only.

Run: ``PORT=8023 python3 qa/20261223b-s3/serve.py`` (PORT defaults to 8023).
"""

import http.server
import os

TITLE = "Shop hours"
HEADING = "QA-20261223B-S3 shop hours"
LINE = "Open 9 to 18"
NOT_FOUND = "No such page"


def render_page() -> str:
    """Return the HTML page with the heading and the opening-hours line."""
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        f"<title>{TITLE}</title>\n"
        "<style>body { background-color: lightyellow; } h1 { color: darkgreen; }</style>\n"
        "</head>\n"
        "<body>\n"
        f"<h1>{HEADING}</h1>\n"
        f"<p>{LINE}</p>\n"
        "</body>\n"
        "</html>\n"
    )


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/":
            self._send(200, "text/html; charset=utf-8", render_page())
        else:
            self._send(404, "text/plain; charset=utf-8", NOT_FOUND)

    def _send(self, status: int, content_type: str, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    port = int(os.environ.get("PORT", "8023"))
    with http.server.HTTPServer(("127.0.0.1", port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
