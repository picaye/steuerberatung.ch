#!/usr/bin/env python3
"""Print stylesheet regression gate (t_a9a149c4)."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / "assets" / "redesign.css"


class PrintStylesTest(unittest.TestCase):
    def test_print_block_hides_navigation_footer_and_article_chrome(self) -> None:
        text = CSS.read_text(encoding="utf-8")
        match = re.search(r"@media\s+print\s*\{(.*?)\n\}", text, re.S)
        self.assertIsNotNone(match, "assets/redesign.css has no @media print block")
        block = match.group(1)
        self.assertRegex(block, r"print-hide|\.site-header", "print block does not target navigation")
        for selector in (".site-header", ".site-footer", ".main-nav", ".toc", ".related-section", ".lead-cta"):
            with self.subTest(selector=selector):
                self.assertIn(selector, block)
                self.assertRegex(block, re.escape(selector) + r"[^{}]*\{[^}]*display:\s*none\s*!important")
        self.assertIn("@page", text)
        self.assertIn("margin", text)

    def test_guide_pages_load_the_print_stylesheet(self) -> None:
        for relative, prefix in (
            ("13-ahv-rente-dezember-2026.html", "assets/"),
            ("en/13-ahv-rente-dezember-2026.html", "../assets/"),
        ):
            text = (ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(relative=relative):
                self.assertIn(f'href="{prefix}redesign.css?v=1"', text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
