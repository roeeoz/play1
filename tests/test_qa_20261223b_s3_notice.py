import pathlib
from html.parser import HTMLParser

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTICE_PATH = REPO_ROOT / "qa" / "20261223b-s3" / "notice.html"


class _HeadingCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self._in_h1 = False
        self.headings = []

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self._in_h1 = True
            self.headings.append("")

    def handle_endtag(self, tag):
        if tag == "h1":
            self._in_h1 = False

    def handle_data(self, data):
        if self._in_h1:
            self.headings[-1] += data


def test_notice_page_heading_is_closed_on_friday():
    parser = _HeadingCollector()
    parser.feed(NOTICE_PATH.read_text(encoding="utf-8"))
    parser.close()
    assert [h.strip() for h in parser.headings] == ["Closed on Friday"]
