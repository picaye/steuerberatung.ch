#!/usr/bin/env python3
"""Every search match must be reachable through the shipped show-more control."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH_PAGES = ("suche.html", "en/search.html", "fr/recherche.html", "it/ricerca.html")
NODE_RUN = r"""
const fs = require('fs');
const vm = require('vm');
const path = process.argv[2];
const query = process.argv[3];
function element(id) {
  return {
    id, innerHTML: '', textContent: '', hidden: true, disabled: false,
    value: '', checked: false, events: {}, attributes: {},
    addEventListener(name, fn) { this.events[name] = fn; },
    setAttribute(name, value) { this.attributes[name] = value; },
    getAttribute(name) { return this.attributes[name] || null; },
    focus() {},
  };
}
const els = {};
for (const id of ['search-q', 'search-results', 'search-count', 'search-all',
                  'search-chips', 'search-aud', 'search-more']) els[id] = element(id);
els['search-results'].setAttribute('aria-live', 'polite');
const timers = [];
const context = {
  window: null, document: {
    documentElement: { lang: 'de' },
    getElementById(id) { return els[id] || null; },
  },
  URLSearchParams,
  history: { replaceState() {} },
  location: { search: '?q=' + encodeURIComponent(query), pathname: '/suche.html' },
  setTimeout(fn) { timers.push(fn); }, clearTimeout() {},
};
context.window = context;
vm.createContext(context);
vm.runInContext(fs.readFileSync('assets/search-index.js', 'utf8'), context);
vm.runInContext(fs.readFileSync('assets/search.js', 'utf8'), context);
function links() {
  return [...els['search-results'].innerHTML.matchAll(/<a href="([^"]+)"/g)].map(m => m[1]);
}
function clickMore() {
  if (els['search-more'].events.click) els['search-more'].events.click({ target: els['search-more'] });
}
const initial = { count: els['search-count'].textContent, links: links(), moreHidden: els['search-more'].hidden };
let activations = 0;
for (let i = 0; i < 6 && !els['search-more'].disabled; i++) {
  clickMore(); activations++;
}
clickMore();
clickMore();
const all = links();
console.log(JSON.stringify({
  initial, activations, finalCount: els['search-count'].textContent,
  finalHidden: els['search-more'].hidden, finalDisabled: els['search-more'].disabled,
  resultsAriaLive: els['search-results'].getAttribute('aria-live'),
  links: all, uniqueLinks: [...new Set(all)],
}));
"""


class SearchResultsTest(unittest.TestCase):
    def test_all_matches_are_reachable_for_german_queries(self) -> None:
        expected = {"Steuer": 51, "3a": 17}
        with tempfile.TemporaryDirectory() as tmp:
            harness = Path(tmp) / "harness.js"
            harness.write_text(NODE_RUN, encoding="utf-8")
            for query, total in expected.items():
                with self.subTest(query=query):
                    run = subprocess.run(
                        ["node", str(harness), str(ROOT / "suche.html"), query],
                        cwd=ROOT, capture_output=True, text=True, timeout=30,
                    )
                    self.assertEqual(run.returncode, 0, run.stderr)
                    result = json.loads(run.stdout)
                    self.assertRegex(result["initial"]["count"], rf"^{total} ")
                    self.assertEqual(len(result["initial"]["links"]), 15)
                    self.assertFalse(result["initial"]["moreHidden"])
                    self.assertEqual(len(result["links"]), total)
                    self.assertEqual(len(result["uniqueLinks"]), total)
                    self.assertTrue(result["finalDisabled"])
                    self.assertTrue(result["finalHidden"])
                    self.assertGreaterEqual(result["activations"], 1)
                    self.assertEqual(result["resultsAriaLive"], "polite")
                    self.assertIn("51" if query == "Steuer" else "17", result["finalCount"])

    def test_every_locale_has_an_accessible_show_more_control(self) -> None:
        for page in SEARCH_PAGES:
            with self.subTest(page=page):
                text = (ROOT / page).read_text(encoding="utf-8")
                self.assertIn('id="search-results"', text)
                self.assertIn('aria-live="polite"', text)
                self.assertIn('id="search-more"', text)
                self.assertIn('aria-controls="search-results"', text)
                self.assertIn("showMore", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
