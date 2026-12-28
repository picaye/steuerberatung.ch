#!/usr/bin/env python3
"""RSS/Atom feed and discovery regression gate (t_bcb3ec0a)."""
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
DISCOVERY_PAGES = (
    "index.html", "ratgeber.html",
    "en/index.html", "en/ratgeber.html",
    "fr/index.html", "fr/ratgeber.html",
    "it/index.html", "it/ratgeber.html",
)


class FeedTest(unittest.TestCase):
    def test_generator_emits_three_current_guides_in_both_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--output-dir", tmp],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            rss = minidom.parse(str(Path(tmp) / "feeds.xml"))
            atom = minidom.parse(str(Path(tmp) / "atom.xml"))
            rss_items = rss.getElementsByTagName("item")
            atom_entries = atom.getElementsByTagName("entry")
            self.assertEqual(len(rss_items), 3)
            self.assertEqual(len(atom_entries), 3)
            rss_links = [node.getElementsByTagName("link")[0].firstChild.data for node in rss_items]
            atom_links = [node.getElementsByTagName("link")[0].getAttribute("href") for node in atom_entries]
            self.assertEqual(rss_links, atom_links)
            for link in rss_links:
                self.assertEqual(urlparse(link).scheme, "https")
                self.assertEqual(urlparse(link).netloc, "steuerberatung.ch")
                self.assertTrue(link.endswith(".html"), link)
            self.assertTrue(all(node.getElementsByTagName("pubDate")[0].firstChild.data for node in rss_items))
            self.assertTrue(all(node.getElementsByTagName("published")[0].firstChild.data for node in atom_entries))
            feed_updated = atom.getElementsByTagName("updated")[0].firstChild.data
            self.assertRegex(feed_updated, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
            description = rss.getElementsByTagName("description")[0].firstChild.data
            self.assertEqual(description, "Unabhängige Steuer-Ratgeber für die Schweiz auf Deutsch.")
            self.assertNotIn("vier Sprachen", description)
            feed_nodes = [
                node for node in atom.childNodes
                if node.nodeType == node.ELEMENT_NODE and node.tagName == "feed"
            ]
            self.assertEqual(len(feed_nodes), 1)
            feed_authors = [
                node for node in feed_nodes[0].childNodes
                if node.nodeType == node.ELEMENT_NODE and node.tagName == "author"
            ]
            self.assertEqual(len(feed_authors), 1)
            self.assertEqual(feed_authors[0].getElementsByTagName("name")[0].firstChild.data, "Steuerberatung.ch")
            for entry in atom_entries:
                authors = [
                    node for node in entry.childNodes
                    if node.nodeType == node.ELEMENT_NODE and node.tagName == "author"
                ]
                self.assertEqual(len(authors), 1)
                self.assertEqual(authors[0].getElementsByTagName("name")[0].firstChild.data, "Steuerberatung.ch")

    def test_feed_discovery_is_in_all_eight_locale_hubs(self) -> None:
        for relative in DISCOVERY_PAGES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            head = text.split("</head>", 1)[0]
            with self.subTest(relative=relative):
                self.assertIn('type="application/rss+xml"', head)
                self.assertIn('type="application/atom+xml"', head)
                self.assertIn('href="https://steuerberatung.ch/feeds.xml"', head)
                self.assertIn('href="https://steuerberatung.ch/atom.xml"', head)
    def test_every_article_advertises_both_feeds(self) -> None:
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
                    continue  # staged/draft pages are outside the published Article scope
                if '"@type": "Article"' not in text:
                    continue
                relative = path.relative_to(ROOT).as_posix()
                with self.subTest(relative=relative):
                    self.assertIn('type="application/rss+xml"', head)
                    self.assertIn('type="application/atom+xml"', head)
                    self.assertIn('href="https://steuerberatung.ch/feeds.xml"', head)
                    self.assertIn('href="https://steuerberatung.ch/atom.xml"', head)
                article_pages.append(relative)
        self.assertGreaterEqual(len(article_pages), 204, "published Article page set")


if __name__ == "__main__":
    unittest.main(verbosity=2)
