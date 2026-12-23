import pathlib
from html.parser import HTMLParser

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
NOTICE_PATH = REPO_ROOT / "qa" / "20261223b-s3" / "notice.html"

_TEXT_TAGS = {"h1", "p"}


class _NoticeCollector(HTMLParser):
    """Collects the text of each <h1> and <p>, in document order."""

    def __init__(self):
        super().__init__()
        self._current = None
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag in _TEXT_TAGS:
            self._current = tag
            self.blocks.append([tag, ""])

    def handle_endtag(self, tag):
        if tag == self._current:
            self._current = None

    def handle_data(self, data):
        if self._current is not None:
            self.blocks[-1][1] += data


def _notice_blocks():
    parser = _NoticeCollector()
    parser.feed(NOTICE_PATH.read_text(encoding="utf-8"))
    parser.close()
    return [(tag, text.strip()) for tag, text in parser.blocks]


def test_notice_page_heading_is_closed_on_friday():
    headings = [text for tag, text in _notice_blocks() if tag == "h1"]
    assert headings == ["Closed on Friday"]


def test_notice_page_says_back_on_monday_under_the_heading():
    assert _notice_blocks() == [("h1", "Closed on Friday"), ("p", "Back on Monday")]
