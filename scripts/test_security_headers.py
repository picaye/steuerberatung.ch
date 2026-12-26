#!/usr/bin/env python3
"""Content-Security-Policy delivery gate (t_55c0759f)."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ContentSecurityPolicyTest(unittest.TestCase):
    def test_headers_file_has_the_required_site_wide_policy(self) -> None:
        path = ROOT / "_headers"
        self.assertTrue(path.is_file(), "_headers is missing")
        text = path.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^/\*:?")
        match = re.search(r"(?im)^\s*Content-Security-Policy:\s*(.+)$", text)
        self.assertIsNotNone(match, "missing Content-Security-Policy header")
        policy = match.group(1)
        for directive in (
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline'",
            "style-src 'self' 'unsafe-inline'",
            "connect-src 'self' https://lead.steuerberatung.ch",
            "form-action 'self' https://lead.steuerberatung.ch",
            "frame-ancestors 'none'",
            "object-src 'none'",
        ):
            with self.subTest(directive=directive):
                self.assertIn(directive, policy)

    def test_pages_workflow_publishes_headers(self) -> None:
        text = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("feeds.xml atom.xml _headers *.txt dist/", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
