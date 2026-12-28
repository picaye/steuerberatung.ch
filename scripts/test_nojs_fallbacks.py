#!/usr/bin/env python3
"""No-JavaScript calculator fallback regression gate (t_b37e3594).

Every calculator form must render a static explanation and a useful contact
alternative when the browser does not execute JavaScript. The page set covers
all three calculator surfaces and all four languages (24 forms after the
Säule-3a lead CTA landed in t_7e0cc96b).
"""
from __future__ import annotations

import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = (
    "3a-rechner.html", "en/3a-rechner.html", "fr/3a-rechner.html", "it/3a-rechner.html",
    "bezugsrechner.html", "en/bezugsrechner.html", "fr/bezugsrechner.html", "it/bezugsrechner.html",
    "rechner.html", "en/rechner.html", "fr/rechner.html",    "it/rechner.html",
)
LEAD_CTA_REVEAL = '<noscript><style>.lead-cta[hidden]{display:block}</style></noscript>'
CONTACT = {
    "3a-rechner.html": "kontakt.html",
    "en/3a-rechner.html": "kontakt.html",
    "fr/3a-rechner.html": "kontakt.html",
    "it/3a-rechner.html": "kontakt.html",
    "bezugsrechner.html": "kontakt.html",
    "en/bezugsrechner.html": "kontakt.html",
    "fr/bezugsrechner.html": "kontakt.html",
    "it/bezugsrechner.html": "kontakt.html",
    "rechner.html": "kontakt.html",
    "en/rechner.html": "kontakt.html",
    "fr/rechner.html": "kontakt.html",
    "it/rechner.html": "kontakt.html",
}


class FormParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.forms: list[dict] = []
        self.current: dict | None = None
        self.in_noscript = False

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "form":
            self.current = {"noscript": "", "noscript_tags": 0, "links": []}
            self.forms.append(self.current)
        elif tag == "noscript" and self.current is not None:
            self.in_noscript = True
            self.current["noscript_tags"] += 1
        elif tag == "a" and self.in_noscript and self.current is not None:
            href = dict(attrs).get("href")
            if href:
                self.current["links"].append(href)

    def handle_data(self, data: str) -> None:
        if self.in_noscript and self.current is not None:
            self.current["noscript"] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "noscript":
            self.in_noscript = False
        elif tag == "form":
            self.current = None


class NoJsFallbackTest(unittest.TestCase):
    def test_every_calculator_form_has_a_visible_static_alternative(self) -> None:
        total_forms = 0
        for relative in PAGES:
            text = (ROOT / relative).read_text(encoding="utf-8")
            if "lead-cta-form" in text:
                self.assertIn(
                    LEAD_CTA_REVEAL, text,
                    "the initially hidden lead CTA must be revealed without JavaScript",
                )
            parser = FormParser()
            parser.feed(text)
            parser.close()
            self.assertGreaterEqual(len(parser.forms), 1, relative)
            total_forms += len(parser.forms)
            for index, form in enumerate(parser.forms):
                with self.subTest(page=relative, form=index):
                    self.assertEqual(
                        form["noscript_tags"], 1,
                        "each form needs exactly one static fallback",
                    )
                    self.assertIn(
                        "javascript", form["noscript"].lower(),
                        "each form needs a static JavaScript-required explanation",
                    )
                    self.assertIn(
                        CONTACT[relative], form["links"],
                        "each form needs a useful no-JavaScript contact alternative",
                    )
        self.assertEqual(total_forms, 24, "12 calculator pages must contain 24 forms")


if __name__ == "__main__":
    unittest.main(verbosity=2)
