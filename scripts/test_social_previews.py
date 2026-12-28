#!/usr/bin/env python3
"""Dynamic social-preview regression gate for published Article pages (t_a465670e)."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "scripts" / "article_template.py"
OG_IMAGE = '<meta property="og:image" content="https://steuerberatung.ch/assets/logo-512.png">'
TWITTER_CARD = '<meta name="twitter:card" content="summary_large_image">'
ARTICLE_TYPES = ('"@type": "Article"', '"@type":"Article"')


def published_article_pages() -> list[Path]:
    pages = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in (
            ".git", "node_modules", "dist", ".hermes-patches", "assets",
        ))
        for filename in sorted(filenames):
            if not filename.endswith(".html"):
                continue
            path = Path(dirpath) / filename
            text = path.read_text(encoding="utf-8")
            head = text.split("</head>", 1)[0]
            if 'name="robots"' in head and "noindex" in head:
                continue
            if not any(marker in text for marker in ARTICLE_TYPES):
                continue
            pages.append(path)
    return pages


class SocialPreviewTest(unittest.TestCase):
    def test_every_published_article_has_both_preview_tags(self) -> None:
        pages = published_article_pages()
        self.assertGreaterEqual(len(pages), 204, "published Article page set")
        for path in pages:
            head = path.read_text(encoding="utf-8").split("</head>", 1)[0]
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(relative=relative):
                self.assertIn(OG_IMAGE, head)
                self.assertIn(TWITTER_CARD, head)

    def test_new_article_template_output_has_both_preview_tags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scripts = Path(tmp) / "scripts"
            scripts.mkdir()
            shutil.copy2(TEMPLATE, scripts / "article_template.py")
            for lang in ("de", "en", "fr", "it"):
                result = subprocess.run(
                    [
                        sys.executable, str(scripts / "article_template.py"),
                        lang, "social-preview-probe", "Social preview probe",
                        "Template probe", "<h2>Probe</h2>", "<p>Probe</p>",
                    ],
                    cwd=scripts, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                output = Path(tmp) / ("social-preview-probe.html" if lang == "de" else Path(lang) / "social-preview-probe.html")
                head = output.read_text(encoding="utf-8").split("</head>", 1)[0]
                with self.subTest(lang=lang):
                    self.assertIn(OG_IMAGE, head)
                    self.assertIn(TWITTER_CARD, head)


if __name__ == "__main__":
    unittest.main(verbosity=2)
