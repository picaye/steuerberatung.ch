#!/usr/bin/env python3
"""Sitemap duplicate / non-200 regressions for t_e0d24f0c and t_05df1c79.

The fixture adds a duplicate loc and a definitely-missing loc in turn, proves
validate_site.py rejects each, then removes the mutations and proves the same
fixture returns to a clean pass. Run on origin/main with:
    python3 scripts/test_sitemap_integrity.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_validator(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / "validate_site.py")],
        cwd=str(repo),
        capture_output=True,
        text=True,
        timeout=240,
    )


def copy_source(destination: Path) -> None:
    shutil.copytree(
        ROOT,
        destination,
        ignore=shutil.ignore_patterns(
            ".git", "dist", "node_modules", ".pytest_cache"
        ),
    )


class SitemapIntegrityTest(unittest.TestCase):
    def test_add_and_remove_duplicate_and_non_200_locs(self) -> None:
        missing = "https://steuerberatung.ch/t_05df1c79-missing.html"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            copy_source(repo)
            sitemap = repo / "sitemap-de.xml"
            original = sitemap.read_text(encoding="utf-8")
            url = re.search(r"<loc>([^<]+)</loc>", original).group(1)
            url_entry = re.search(r"<url>.*?</url>", original, re.S).group(0)

            # ADD: an exact duplicate url entry must be named by the integrity
            # gate, not silently collapsed by a set as the scope gate does.
            sitemap.write_text(
                original.replace("</urlset>", f"  {url_entry}\n</urlset>"),
                encoding="utf-8",
            )
            result = run_validator(repo)
            output = result.stdout + result.stderr
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn("sitemap integrity: duplicate loc", output)
            self.assertIn(url, output)

            # REPLACE: a syntactically valid but non-200 loc must fail the
            # HEAD probe even though the rest of the sitemap is healthy.
            sitemap.write_text(
                original.replace(f"<loc>{url}</loc>", f"<loc>{missing}</loc>", 1),
                encoding="utf-8",
            )
            result = run_validator(repo)
            output = result.stdout + result.stderr
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(missing, output)
            self.assertIn("returned 404", output)

            # REMOVE: restoring the original entry must return to ALL OK.
            sitemap.write_text(original, encoding="utf-8")
            result = run_validator(repo)
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("ALL OK", output)


if __name__ == "__main__":
    unittest.main()
