#!/usr/bin/env python3
"""Per-page sitemap lastmod and per-path freshness for t_2260c1ca.

This supersedes the old max(lastmod)-vs-HEAD regression (t_6d69ec5a): a
non-page commit must not fail forever, while a page commit must regenerate its
own entry. The fixture proves a stale page is rejected, exactly one entry moves
after regeneration, and a later script-only commit stays green. Run with:
    python3 scripts/test_sitemap_freshness.py
"""
from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITEMAPS = ["sitemap.xml", "sitemap-de.xml", "sitemap-en.xml", "sitemap-fr.xml", "sitemap-it.xml"]


def run_validator(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / "validate_site.py")],
        cwd=str(repo),
        capture_output=True,
        text=True,
        timeout=240,
    )


def git(repo: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )


def mksitemap(repo: Path) -> None:
    subprocess.run(
        [sys.executable, "scripts/mksitemap.py"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )


def url_entries(repo: Path, name: str = "sitemap-de.xml") -> list[dict[str, str]]:
    text = (repo / name).read_text(encoding="utf-8")
    entries = []
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", block).group(1)
        lastmod = re.search(r"<lastmod>([^<]+)</lastmod>", block).group(1)
        entries.append({"loc": loc, "lastmod": lastmod})
    return entries


def commit_date(repo: Path) -> dt.date:
    ts = int(git(repo, "log", "-1", "--format=%ct").stdout.strip())
    return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).date()


class SitemapFreshnessTest(unittest.TestCase):
    def test_page_commit_regen_and_script_only_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            shutil.copytree(
                ROOT,
                repo,
                ignore=shutil.ignore_patterns(".git", "dist", "node_modules", ".pytest_cache"),
            )
            git(repo, "init", "-q")
            git(repo, "config", "user.email", "test@example.invalid")
            git(repo, "config", "user.name", "Regression fixture")
            git(repo, "add", "-A")

            # All source and its initial sitemap share a date ten days in the past.
            old = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=10)
            old_rfc = old.strftime("%Y-%m-%dT%H:%M:%SZ")
            env = os.environ.copy()
            env.update(GIT_AUTHOR_DATE=old_rfc, GIT_COMMITTER_DATE=old_rfc)
            git(repo, "commit", "-q", "-m", "fixture: initial pages", env=env)
            mksitemap(repo)
            git(repo, "add", *SITEMAPS)
            git(repo, "commit", "-q", "--allow-empty", "-m", "fixture: initial sitemap", env=env)
            baseline = {e["loc"]: e["lastmod"] for e in url_entries(repo)}
            self.assertGreater(len(baseline), 1)

            # Choose a concrete article rather than a directory/index URL.
            page_loc = next(
                e["loc"]
                for e in url_entries(repo)
                if e["loc"].startswith("https://steuerberatung.ch/")
                and not e["loc"].rstrip("/").endswith(("suche", "search", "recherche", "ricerca"))
                and "/" in e["loc"][len("https://steuerberatung.ch/"):]
            )
            relative_page = page_loc[len("https://steuerberatung.ch/"):]
            page = repo / relative_page
            page.write_text(page.read_text(encoding="utf-8") + "\n<!-- t_2260c1ca fixture -->\n", encoding="utf-8")
            git(repo, "add", relative_page)
            git(repo, "commit", "-q", "-m", "fixture: one page content change")

            # A content commit without mksitemap regeneration is stale for that path.
            result = run_validator(repo)
            output = result.stdout + result.stderr
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn("sitemap per-path freshness", output)
            self.assertIn(relative_page, output)

            # Regeneration moves exactly this entry; every other entry keeps its date.
            mksitemap(repo)
            after = url_entries(repo)
            head_date = commit_date(repo).isoformat()
            changed = [e for e in after if e["lastmod"] == head_date]
            self.assertEqual(len(changed), 1, after)
            self.assertEqual(changed[0]["loc"], page_loc)
            for entry in after:
                if entry["loc"] != page_loc:
                    self.assertEqual(entry["lastmod"], baseline[entry["loc"]])

            git(repo, "add", relative_page, *SITEMAPS)
            git(repo, "commit", "-q", "-m", "fixture: per-page lastmod regeneration")

            # A later non-page commit has no per-path freshness obligation.
            script_only = repo / "scripts" / "mksitemap.py"
            script_only.write_text(script_only.read_text(encoding="utf-8") + "\n# t_2260c1ca non-page HEAD\n", encoding="utf-8")
            git(repo, "add", "scripts/mksitemap.py")
            future = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)
            future_rfc = future.strftime("%Y-%m-%dT%H:%M:%SZ")
            env.update(GIT_AUTHOR_DATE=future_rfc, GIT_COMMITTER_DATE=future_rfc)
            git(repo, "commit", "-q", "-m", "fixture: script-only future HEAD", env=env)
            result = run_validator(repo)
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("ALL OK", output)


    def test_dirty_page_is_stamped_today_before_publish_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            shutil.copytree(
                ROOT,
                repo,
                ignore=shutil.ignore_patterns(".git", "dist", "node_modules", ".pytest_cache"),
            )
            git(repo, "init", "-q")
            git(repo, "config", "user.email", "test@example.invalid")
            git(repo, "config", "user.name", "Regression fixture")
            git(repo, "add", "-A")
            old = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=10)
            old_rfc = old.strftime("%Y-%m-%dT%H:%M:%SZ")
            env = os.environ.copy()
            env.update(GIT_AUTHOR_DATE=old_rfc, GIT_COMMITTER_DATE=old_rfc)
            git(repo, "commit", "-q", "-m", "fixture: pre-commit page", env=env)
            page_loc = next(
                e["loc"]
                for e in url_entries(repo)
                if e["loc"].startswith("https://steuerberatung.ch/")
                and "/" in e["loc"][len("https://steuerberatung.ch/"):]
            )
            relative_page = page_loc[len("https://steuerberatung.ch/"):]
            page = repo / relative_page
            page.write_text(page.read_text(encoding="utf-8") + "\n<!-- staged fixture -->\n", encoding="utf-8")
            git(repo, "add", relative_page)
            mksitemap(repo)
            entry = next(e for e in url_entries(repo) if e["loc"] == page_loc)
            self.assertEqual(entry["lastmod"], dt.date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
