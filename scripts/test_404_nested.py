#!/usr/bin/env python3
"""Nested-path 404 regression (t_1b03db21).

The custom 404 page is served for EVERY missing URL, including /en/..., /fr/...
and /it/... contexts. Relative `assets/...` and navigation hrefs therefore
resolve under the locale path and 404 there. Every local reference must be
root-relative so the same document works from any base.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "404.html"


def local_refs(text):
    refs = []
    for attr in ("href", "src"):
        for value in re.findall(attr + r"=\"([^\"]+)\"", text):
            if value.startswith(("http", "mailto:", "tel:", "#", "data:", "javascript:")):
                continue
            refs.append(value)
    return refs


class Nested404Test(unittest.TestCase):
    def test_every_local_ref_is_root_relative(self):
        refs = local_refs(PAGE.read_text(encoding="utf-8"))
        self.assertTrue(refs, "no local references parsed")
        relative = sorted({r for r in refs if not r.startswith("/")})
        self.assertEqual(relative, [], "relative refs break under /en/ /fr/ /it/ 404 contexts")

    def test_every_root_relative_ref_resolves_to_a_file(self):
        text = PAGE.read_text(encoding="utf-8")
        missing = []
        for ref in sorted(set(local_refs(text))):
            path = ref.split("#")[0].split("?")[0].lstrip("/")
            if not path:
                continue
            if not (ROOT / path).exists():
                missing.append(ref)
        self.assertEqual(missing, [], "404.html references files that do not exist")

    def test_recovery_links_keep_their_destination_intent(self):
        text = PAGE.read_text(encoding="utf-8")
        for href in ("/index.html", "/ratgeber.html", "/en/", "/fr/", "/it/", "/suche.html"):
            self.assertIn('href="' + href + '"', text, href)

    def test_inline_pathname_locale_switch_is_present(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text.count("const match = location.pathname.match"), 1)
        self.assertIn("const lang = match ? match[1] : 'de';", text)
        self.assertIn("document.documentElement.lang = lang;", text)
        self.assertIn("const copy = {", text)
        for heading in (
            "404 – Seite nicht gefunden",
            "404 – Page not found",
            "404 – Page non trouvée",
            "404 – Pagina non trovata",
        ):
            self.assertIn(heading, text)
        self.assertEqual(text.count("locale404Ready"), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
