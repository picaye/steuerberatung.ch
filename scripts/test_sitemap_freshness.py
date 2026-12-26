#!/usr/bin/env python3
"""Sitemap freshness regression for t_6d69ec5a.

The current tree must pass validate_site.py (including its section-9 freshness
gate). A temporary fixture with every lastmod seven days behind HEAD must fail
with the freshness error. Run on origin/main with:
    python3 scripts/test_sitemap_freshness.py
"""
from __future__ import annotations

import datetime as dt
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITEMAPS = [
    "sitemap.xml",
    "sitemap-de.xml",
    "sitemap-en.xml",
    "sitemap-fr.xml",
    "sitemap-it.xml",
]


def run_validator(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / "validate_site.py")],
        cwd=str(repo),
        capture_output=True,
        text=True,
        timeout=240,
    )


class SitemapFreshnessTest(unittest.TestCase):
    def test_current_sitemap_passes_origin_main_validator(self) -> None:
        result = run_validator(ROOT)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("ALL OK", output)

    def test_seven_day_stale_fixture_fails(self) -> None:
        head_ts = int(
            subprocess.check_output(
                ["git", "-C", str(ROOT), "log", "-1", "--format=%ct"],
                text=True,
            ).strip()
        )
        head_day = dt.datetime.fromtimestamp(head_ts, tz=dt.timezone.utc).date()
        stale_day = head_day - dt.timedelta(days=7)

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            shutil.copytree(
                ROOT,
                repo,
                ignore=shutil.ignore_patterns(
                    ".git", "dist", "node_modules", ".pytest_cache"
                ),
            )
            for name in SITEMAPS:
                path = repo / name
                text = path.read_text(encoding="utf-8")
                text = re.sub(
                    r"<lastmod>[^<]+</lastmod>",
                    f"<lastmod>{stale_day.isoformat()}</lastmod>",
                    text,
                )
                path.write_text(text, encoding="utf-8")

            # validate_site.py reads HEAD only when a git repository is present.
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email", "test@example.invalid"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "Regression fixture"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-q", "--allow-empty", "-m", "fixture HEAD"],
                check=True,
            )
            result = run_validator(repo)

        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("sitemap: newest lastmod", output)
        self.assertIn("older than HEAD commit date", output)


if __name__ == "__main__":
    unittest.main()
