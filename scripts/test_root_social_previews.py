#!/usr/bin/env python3
"""Locale-root social-preview regression gate (t_a9988e42).

The four locale roots must retain their localized Open Graph copy and expose an
absolute Twitter image with explicit intrinsic dimensions. Run:
python3 scripts/test_root_social_previews.py
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://steuerberatung.ch"
PAGES = {"de": "index.html", "en": "en/index.html", "fr": "fr/index.html", "it": "it/index.html"}
OG_IMAGE = f'<meta property="og:image" content="{SITE}/assets/logo-512.png">'
TWITTER_CARD = '<meta name="twitter:card" content="summary_large_image">'
TWITTER_IMAGE = f'<meta name="twitter:image" content="{SITE}/assets/logo-512.png">'


class RootSocialPreviewTest(unittest.TestCase):
    def test_every_locale_root_has_one_absolute_preview(self):
        for lang, relative in PAGES.items():
            with self.subTest(lang=lang):
                head = (ROOT / relative).read_text(encoding="utf-8").split("</head>", 1)[0]
                self.assertEqual(head.count(OG_IMAGE), 1)
                self.assertEqual(head.count(TWITTER_CARD), 1)
                self.assertEqual(head.count(TWITTER_IMAGE), 1)
                self.assertIn('<meta property="og:image:width" content="512">', head)
                self.assertIn('<meta property="og:image:height" content="512">', head)
                self.assertIn('<meta name="twitter:image:width" content="512">', head)
                self.assertIn('<meta name="twitter:image:height" content="512">', head)
                self.assertRegex(head, r'<meta property="og:title" content=".+">')
                self.assertRegex(head, r'<meta property="og:description" content=".+">')

    def test_preview_image_asset_is_present_and_nonempty(self):
        image = ROOT / "assets" / "logo-512.png"
        self.assertTrue(image.is_file())
        self.assertGreater(image.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
