#!/usr/bin/env python3
"""Calculator social-preview regression gate (t_6463634d).

Enumerates the 12 calculator URLs from the four child sitemaps and checks the
exact shipped head metadata.  Run: python3 scripts/test_calculator_social_previews.py
"""
from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://steuerberatung.ch"
CALCULATORS = {"3a-rechner.html", "bezugsrechner.html", "rechner.html"}
OG_IMAGE = '<meta property="og:image" content="https://steuerberatung.ch/assets/logo-512.png">'
TWITTER_CARD = '<meta name="twitter:card" content="summary_large_image">'
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def calculator_pages() -> list[Path]:
    pages = []
    for lang in ("de", "en", "fr", "it"):
        tree = ET.parse(ROOT / f"sitemap-{lang}.xml")
        for element in tree.getroot().iter(NS + "url"):
            url = element.findtext(NS + "loc", "").strip()
            path = urlparse(url).path.lstrip("/")
            if path in CALCULATORS or (lang != "de" and path.startswith(lang + "/") and path.split("/", 1)[1] in CALCULATORS):
                pages.append(ROOT / path)
    return pages


class CalculatorSocialPreviewTest(unittest.TestCase):
    def test_child_sitemaps_enumerate_twelve_calculator_pages(self):
        pages = calculator_pages()
        self.assertEqual(len(pages), 12)
        self.assertEqual(len(set(pages)), 12)

    def test_every_calculator_has_exactly_one_absolute_preview(self):
        for path in calculator_pages():
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(relative=relative):
                head = path.read_text(encoding="utf-8").split("</head>", 1)[0]
                self.assertEqual(head.count(OG_IMAGE), 1)
                self.assertEqual(head.count(TWITTER_CARD), 1)

    def test_preview_image_asset_is_present_and_nonempty(self):
        image = ROOT / "assets" / "logo-512.png"
        self.assertTrue(image.is_file())
        self.assertGreater(image.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
