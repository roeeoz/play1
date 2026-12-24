"""Q23S4-2: checks for the static greeting page beside this file.

Run: ``python3 -m unittest -v qa/20261223-s4/test_greeting.py``
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent
PAGE = HERE / "greeting.html"
GREETING_TXT = HERE / "greeting.txt"


class _H1Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.headings: list[str] = []
        self._in_h1 = False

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


class GreetingPageTest(unittest.TestCase):
    def setUp(self) -> None:
        self.html = PAGE.read_text(encoding="utf-8")

    def test_has_no_javascript(self) -> None:
        self.assertNotRegex(self.html, re.compile(r"<script", re.IGNORECASE))
        self.assertNotRegex(self.html, re.compile(r"\son[a-z]+\s*=", re.IGNORECASE))

    @unittest.skipUnless(GREETING_TXT.exists(), "greeting.txt not added yet (Q23S4-1)")
    def test_heading_matches_greeting_txt(self) -> None:
        lines = GREETING_TXT.read_text(encoding="utf-8").splitlines()
        greeting = lines[0].strip() if lines else ""
        parser = _H1Parser()
        parser.feed(self.html)
        self.assertEqual(len(parser.headings), 1)
        self.assertEqual(parser.headings[0].strip(), greeting)


if __name__ == "__main__":
    unittest.main()
