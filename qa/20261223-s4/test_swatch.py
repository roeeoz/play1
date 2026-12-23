"""Checks the QA S4 swatch page has its heading and its three labels."""

import unittest
from pathlib import Path

PAGE = Path(__file__).resolve().parent / "swatch.html"


class SwatchPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")

    def test_heading(self):
        self.assertIn("<h1>QA S4 swatch</h1>", self.html)

    def test_labels(self):
        for label in ("Red", "Green", "Blue"):
            with self.subTest(label=label):
                self.assertIn(f">{label}<", self.html)


if __name__ == "__main__":
    unittest.main()
