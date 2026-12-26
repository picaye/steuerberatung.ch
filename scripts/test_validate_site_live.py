#!/usr/bin/env python3
"""Live-link regressions for validate_site.py (t_7d64af0d / t_6a582c2d).

These are integration tests: they contact https://steuerberatung.ch and run
validate_site.py from a temporary source tree. The mutation cases prove that a
dead search-index slug, sitemap URL, or search-page count drift is named and
fails the gate; the clean cases prove every current sitemap URL is live and all
four live search pages agree with the live index.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent


class ValidateSiteLiveLinkTest(unittest.TestCase):
    LIVE_BASE = "https://steuerberatung.ch/"
    SEARCH_PAGES = ("suche.html", "en/search.html", "fr/recherche.html", "it/ricerca.html")

    def fetch_live(self, relative_url):
        request = Request(
            self.LIVE_BASE + relative_url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; validate_site_live/1.0)"},
        )
        with urlopen(request, timeout=30) as response:
            self.assertEqual(response.status, 200)
            return response.read().decode("utf-8")

    def run_validator(self, repo):
        return subprocess.run(
            [sys.executable, str(repo / "scripts" / "validate_site.py")],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=240,
        )

    def copy_source(self, destination):
        shutil.copytree(
            ROOT,
            destination,
            ignore=shutil.ignore_patterns(
                ".git", "dist", "node_modules", ".pytest_cache"
            ),
        )

    def test_all_current_sitemap_urls_return_200(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_validator(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "sitemap live gate: 360/360 urls returned 200",
            result.stdout,
        )

    def test_missing_search_index_slug_is_named_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            self.copy_source(repo)
            index = repo / "assets" / "search-index.js"
            text = index.read_text(encoding="utf-8")
            match = re.search(r'"s"\s*:\s*"([^"]+)"', text)
            self.assertIsNotNone(match)
            missing = "definitely-missing-t_7d64af0d"
            text = text[: match.start(1)] + missing + text[match.end(1) :]
            index.write_text(text, encoding="utf-8")
            result = self.run_validator(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(missing, result.stdout + result.stderr)
        self.assertIn("search-index live", result.stdout + result.stderr)

    def test_missing_sitemap_url_is_named_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            self.copy_source(repo)
            sitemap = repo / "sitemap-de.xml"
            text = sitemap.read_text(encoding="utf-8")
            missing = "https://steuerberatung.ch/t_6a582c2d-missing.html"
            text = re.sub(
                r"<loc>https://steuerberatung\.ch/[^<]+</loc>",
                f"<loc>{missing}</loc>",
                text,
                count=1,
            )
            sitemap.write_text(text, encoding="utf-8")
            result = self.run_validator(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(missing, result.stdout + result.stderr)
        self.assertIn("sitemap live", result.stdout + result.stderr)


    def test_all_live_search_pages_match_live_index(self):
        index_text = self.fetch_live("assets/search-index.js")
        match = re.search(r"window\.SEARCH_INDEX\s*=\s*(\[.*\])\s*;?\s*$", index_text, re.S)
        self.assertIsNotNone(match, "live search index has no window.SEARCH_INDEX array")
        entries = json.loads(match.group(1))
        self.assertGreater(len(entries), 0)

        for page in self.SEARCH_PAGES:
            html = self.fetch_live(page)
            intro = re.search(r'<p class="search-intro[^"]*"[^>]*>(.*?)</p>', html, re.S)
            self.assertIsNotNone(intro, page)
            stated = re.search(r"<strong>(\d+)\s*([^<]*?)</strong>", intro.group(1))
            self.assertIsNotNone(stated, page)
            self.assertEqual(
                int(stated.group(1)),
                len(entries),
                f"{page}: live count disagrees with {len(entries)} index entries",
            )

    def test_search_page_count_drift_is_named_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            self.copy_source(repo)
            page = repo / "suche.html"
            text = page.read_text(encoding="utf-8")
            stated = re.search(r"<strong>(\d+)\s*([^<]*?)</strong>", text)
            self.assertIsNotNone(stated)
            drifted = str(int(stated.group(1)) + 1)
            text = text[: stated.start(1)] + drifted + text[stated.end(1) :]
            page.write_text(text, encoding="utf-8")
            result = self.run_validator(repo)
        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("suche.html", output)
        self.assertIn(f"search-intro states {drifted}", output)
        self.assertIn("assets/search-index.js holds", output)

    def test_stale_search_index_version_is_named_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            self.copy_source(repo)
            page = repo / "suche.html"
            text = page.read_text(encoding="utf-8")
            self.assertIn('assets/search-index.js?v=4', text)
            page.write_text(
                text.replace('assets/search-index.js?v=4', 'assets/search-index.js?v=3'),
                encoding="utf-8",
            )
            result = self.run_validator(repo)
        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("search-index version", output)
        self.assertIn("suche.html", output)


if __name__ == "__main__":
    unittest.main()
