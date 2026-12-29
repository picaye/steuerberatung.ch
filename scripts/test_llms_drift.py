#!/usr/bin/env python3
"""CI drift and coverage guards for the generated llms.txt catalogue."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = ROOT / "scripts" / "gen_llms.py"


class LlmsDriftTest(unittest.TestCase):
    def generate(self, tmp: str) -> str:
        generated = Path(tmp) / "llms.txt"
        result = subprocess.run(
            [sys.executable, str(GENERATOR), "--output", str(generated)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(generated.is_file(), "generator wrote no temp catalogue")
        return generated.read_text(encoding="utf-8")

    def test_generator_temp_output_matches_committed_catalogue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "llms.txt"
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--output", str(generated)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                generated.read_bytes(), (ROOT / "llms.txt").read_bytes(),
                "llms.txt differs from the generator output; run scripts/gen_llms.py",
            )

    def test_generator_rejects_unknown_output_path(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GENERATOR), "--output", "/definitely/not/a/writable/target/llms.txt"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_locale_sections_have_77_matching_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            text = self.generate(tmp)
            sections = re.split(r"(?m)^## ", text)[1:]
            self.assertEqual(len(sections), 5)
            for index, (lang, prefix) in enumerate((("DE", ""), ("EN", "en/"), ("FR", "fr/"), ("IT", "it/"))):
                with self.subTest(lang=lang):
                    self.assertTrue(sections[index].startswith(f"{lang} (77 guides)\n"))
                    body = sections[index]
                    links = re.findall(r"\]\((https://steuerberatung\.ch/[^)]+)\)", body)
                    self.assertEqual(len(links), 77)
                    for url in links:
                        self.assertTrue(url.startswith(f"https://steuerberatung.ch/{prefix}"), url)

    def test_all_26_canton_guides_are_listed_in_every_locale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            text = self.generate(tmp)
            sections = re.split(r"(?m)^## ", text)[1:]
            for index, (lang, sitemap) in enumerate((("DE", "sitemap-de.xml"), ("EN", "sitemap-en.xml"),
                                                     ("FR", "sitemap-fr.xml"), ("IT", "sitemap-it.xml"))):
                with self.subTest(lang=lang):
                    root = ET.parse(ROOT / sitemap).getroot()
                    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
                    expected = {
                        node.findtext(ns + "loc").strip()
                        for node in root.iter(ns + "url")
                        if "/kanton/" in node.findtext(ns + "loc", "")
                    }
                    self.assertEqual(len(expected), 26)
                    body = sections[index]
                    actual = {
                        url for url in re.findall(r"\]\((https://steuerberatung\.ch/[^)]+)\)", body)
                        if "/kanton/" in url
                    }
                    self.assertEqual(actual, expected)
                    self.assertEqual(len(actual), 26)


class LlmsToolsTest(unittest.TestCase):
    """Calculators and feed discovery remain in the generated catalogue."""

    def generate(self, tmp: str) -> str:
        generated = Path(tmp) / "llms.txt"
        result = subprocess.run(
            [sys.executable, str(GENERATOR), "--output", str(generated)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return generated.read_text(encoding="utf-8")

    def test_tools_section_links_calculators_and_feeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            text = self.generate(tmp)
            sections = re.split(r"(?m)^## ", text)[1:]
            tools = [sec for sec in sections if sec.startswith("Tools\n")]
            self.assertEqual(len(tools), 1, "missing ## Tools section")
            for url in ("https://steuerberatung.ch/3a-rechner.html",
                        "https://steuerberatung.ch/bezugsrechner.html",
                        "https://steuerberatung.ch/rechner.html",
                        "https://steuerberatung.ch/feeds.xml",
                        "https://steuerberatung.ch/atom.xml"):
                self.assertIn(url, tools[0], url)


if __name__ == "__main__":
    unittest.main(verbosity=2)
