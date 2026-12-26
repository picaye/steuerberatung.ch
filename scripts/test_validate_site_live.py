#!/usr/bin/env python3
"""Live-link regressions for validate_site.py (t_7d64af0d / t_6a582c2d).

These are integration tests: they contact https://steuerberatung.ch and run
validate_site.py from a temporary source tree. The mutation cases prove that a
dead search-index slug or sitemap URL is named and fails the gate; the clean
case proves every current sitemap URL is live.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ValidateSiteLiveLinkTest(unittest.TestCase):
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
