#!/usr/bin/env python3
"""Regression gates for article JSON-LD and static site assets."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://steuerberatung.ch"


def html_files():
    files = sorted(ROOT.glob("*.html"))
    for lang in ("en", "fr", "it"):
        files.extend(sorted((ROOT / lang).glob("*.html")))
        kanton = ROOT / lang / "kanton"
        if kanton.is_dir():
            files.extend(sorted(kanton.glob("*.html")))
    kanton = ROOT / "kanton"
    if kanton.is_dir():
        files.extend(sorted(kanton.glob("*.html")))
    return [p for p in files if not p.name.startswith("yandex_")]


class SiteAssetsTest(unittest.TestCase):
    def test_article_jsonld_contexts(self):
        articles = 0
        invalid = []
        for path in html_files():
            text = path.read_text(encoding="utf-8")
            head = text[:2000]
            if 'name="robots"' in head and "noindex" in head:
                continue
            is_kanton = "kanton" in path.relative_to(ROOT).parts
            for block in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', text, re.S
            ):
                try:
                    data = json.loads(block)
                except json.JSONDecodeError as exc:
                    invalid.append((str(path.relative_to(ROOT)), str(exc)))
                    continue
                nodes = data if isinstance(data, list) else [data]
                for node in nodes:
                    if isinstance(node, dict) and node.get("@type") == "Article":
                        if not is_kanton:
                            articles += 1
                        if node.get("@context") != "https://schema.org":
                            invalid.append(
                                (str(path.relative_to(ROOT)), node.get("@context"))
                            )
        self.assertEqual(articles, 204, "published Article JSON-LD count")
        self.assertEqual(invalid, [], "Article JSON-LD parse/context errors")

    def test_skip_link_precedes_navigation(self):
        missing = []
        for path in html_files():
            text = path.read_text(encoding="utf-8")
            body = re.search(r"<body[^>]*>(.*)", text, re.S)
            if not body:
                missing.append((str(path.relative_to(ROOT)), "missing body"))
                continue
            prefix = body.group(1).lstrip()
            if not re.match(
                r'<a class="skip-link" href="#main"[^>]*>[^<]+</a>', prefix
            ):
                missing.append(str(path.relative_to(ROOT)))
            if not re.search(r'<main id="main"[^>]*>', text):
                missing.append(str(path.relative_to(ROOT)) + ":main")
        self.assertEqual(missing, [], "pages without a first-focus skip link")

    def test_favicon_is_present(self):
        path = ROOT / "favicon.ico"
        self.assertTrue(path.is_file(), "favicon.ico is missing")
        data = path.read_bytes()
        self.assertTrue(
            data.startswith(b"\x89PNG\r\n\x1a\n")
            or data.startswith(b"\x00\x00\x01\x00")
            or data.startswith(b"\x01\x00\x00\x00\x01\x00"),
            "favicon is neither PNG nor ICO",
        )
        self.assertGreater(len(data), 100)

    def test_llms_txt_discovery(self):
        path = ROOT / "llms.txt"
        self.assertTrue(path.is_file(), "llms.txt is missing")
        text = path.read_text(encoding="utf-8")
        self.assertTrue(re.search(r"(?m)^# .+\n", text), "missing top-level heading")
        links = re.findall(r"https://steuerberatung\.ch/[^\s)\]]+\.html", text)
        self.assertGreaterEqual(len(links), 20)
        self.assertEqual(len(links), len(set(links)), "duplicate llms links")
        for prefix in ("", "/en/", "/fr/", "/it/"):
            self.assertTrue(
                any(
                    url.startswith(SITE + prefix)
                    for url in links
                ),
                "missing language " + repr(prefix),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
