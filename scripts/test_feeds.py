#!/usr/bin/env python3
"""RSS/Atom generation and locale-aware discovery regression gate."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom as minidom
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = ROOT / "scripts" / "gen_feeds.py"
DISCOVERY_PAGES = tuple(
    f"{prefix}index.html" for prefix in ("", "en/", "fr/", "it/")
) + tuple(
    f"{prefix}ratgeber.html" for prefix in ("", "en/", "fr/", "it/")
)
LOCALES = {
    "de": {"prefix": "", "language": "de-CH", "description": "Unabhängige Steuer-Ratgeber für die Schweiz auf Deutsch."},
    "en": {"prefix": "en/", "language": "en", "description": "Independent Swiss tax guides in English."},
    "fr": {"prefix": "fr/", "language": "fr", "description": "Guides fiscaux suisses indépendants en français."},
    "it": {"prefix": "it/", "language": "it", "description": "Guide fiscali svizzeri indipendenti in italiano."},
}


class FeedTest(unittest.TestCase):
    def test_generator_emits_three_current_guides_for_every_locale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--output-dir", tmp],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for lang, locale in LOCALES.items():
                prefix = locale["prefix"]
                rss_path = Path(tmp) / prefix / "feeds.xml"
                atom_path = Path(tmp) / prefix / "atom.xml"
                if lang == "de":
                    rss_path = Path(tmp) / "feeds.xml"
                    atom_path = Path(tmp) / "atom.xml"
                rss = minidom.parse(str(rss_path))
                atom = minidom.parse(str(atom_path))
                rss_items = rss.getElementsByTagName("item")
                atom_entries = atom.getElementsByTagName("entry")
                self.assertEqual(len(rss_items), 3, lang)
                self.assertEqual(len(atom_entries), 3, lang)
                rss_links = [node.getElementsByTagName("link")[0].firstChild.data for node in rss_items]
                atom_links = [node.getElementsByTagName("link")[0].getAttribute("href") for node in atom_entries]
                self.assertEqual(rss_links, atom_links, lang)
                for link in rss_links:
                    self.assertEqual(urlparse(link).scheme, "https", lang)
                    self.assertEqual(urlparse(link).netloc, "steuerberatung.ch", lang)
                    self.assertTrue(link.startswith(f"https://steuerberatung.ch/{prefix}"), (lang, link))
                    self.assertTrue(link.endswith(".html"), link)
                self.assertEqual(rss.getElementsByTagName("language")[0].firstChild.data, locale["language"], lang)
                self.assertEqual(rss.getElementsByTagName("description")[0].firstChild.data, locale["description"], lang)
                feed = [n for n in atom.childNodes if n.nodeType == n.ELEMENT_NODE and n.tagName == "feed"]
                self.assertEqual(len(feed), 1, lang)
                self.assertEqual(feed[0].getAttribute("xml:lang"), locale["language"], lang)
                expected_title = {"de": "Steuerberatung.ch — Ratgeber", "en": "Steuerberatung.ch — Guides",
                                  "fr": "Steuerberatung.ch — Guides", "it": "Steuerberatung.ch — Guide"}[lang]
                self.assertEqual(feed[0].getElementsByTagName("title")[0].firstChild.data,
                                 expected_title, lang)
                self.assertEqual(feed[0].getElementsByTagName("link")[0].getAttribute("href"),
                                 f"https://steuerberatung.ch/{prefix}", lang)
                self.assertEqual(feed[0].getElementsByTagName("link")[1].getAttribute("href"),
                                 f"https://steuerberatung.ch/{prefix}atom.xml", lang)
                for entries, tag in ((rss_items, "pubDate"), (atom_entries, "published")):
                    self.assertTrue(all(n.getElementsByTagName(tag)[0].firstChild.data for n in entries), lang)

    def test_feed_discovery_is_localized_in_all_eight_locale_hubs(self) -> None:
        for relative in DISCOVERY_PAGES:
            lang = relative.split("/")[0] if "/" in relative else "de"
            prefix = LOCALES[lang]["prefix"]
            text = (ROOT / relative).read_text(encoding="utf-8")
            head = text.split("</head>", 1)[0]
            with self.subTest(relative=relative):
                self.assertIn('type="application/rss+xml"', head)
                self.assertIn('type="application/atom+xml"', head)
                self.assertIn(f'href="https://steuerberatung.ch/{prefix}feeds.xml"', head)
                self.assertIn(f'href="https://steuerberatung.ch/{prefix}atom.xml"', head)
                if lang != "de":
                    self.assertNotIn('href="https://steuerberatung.ch/feeds.xml"', head)

    def test_every_article_advertises_its_own_feeds(self) -> None:
        article_pages = []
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
                if '"@type": "Article"' not in text and '"@type":"Article"' not in text:
                    continue
                relative = path.relative_to(ROOT).as_posix()
                lang = relative.split("/")[0] if "/" in relative else "de"
                prefix = LOCALES[lang]["prefix"]
                with self.subTest(relative=relative):
                    self.assertIn('type="application/rss+xml"', head)
                    self.assertIn('type="application/atom+xml"', head)
                    self.assertIn(f'href="https://steuerberatung.ch/{prefix}feeds.xml"', head)
                    self.assertIn(f'href="https://steuerberatung.ch/{prefix}atom.xml"', head)
                article_pages.append(relative)
        self.assertGreaterEqual(len(article_pages), 204, "published Article page set")


if __name__ == "__main__":
    unittest.main(verbosity=2)
