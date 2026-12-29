#!/usr/bin/env python3
"""Non-positive withdrawal-saving presentation regression (t_4514b436).

Executes the real inline calculator JavaScript and shipped tax engine for all
four locales. Run: python3 scripts/test_bezugsrechner_savings.py
"""
from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {
    "de": "bezugsrechner.html",
    "en": "en/bezugsrechner.html",
    "fr": "fr/bezugsrechner.html",
    "it": "it/bezugsrechner.html",
}
EXPECTED = {
    "de": "Keine messbare Ersparnis durch Staffelung.",
    "en": "No measurable saving from staggering.",
    "fr": "Aucune économie mesurable grâce à l’échelonnement.",
    "it": "Nessun risparmio misurabile dalla scaglionatura.",
}
NODE_RUN = r"""
const fs = require('fs');
const vm = require('vm');
const page = process.argv[2];
const html = fs.readFileSync(page, 'utf8');
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(match => match[1]);
const dictionary = blocks.find(text => text.includes('window.BR_I18N='));
const boot = blocks.find(text => text.includes("document.getElementById('br-form')"));
if (!dictionary || !boot) throw new Error('missing BR dictionary or boot script');
const form = {
  amount: {value: '1000'},
  n: {value: '2'},
  canton: {value: 'ZH'},
  submit: null,
  addEventListener(type, handler) { if (type === 'submit') this.submit = handler; },
};
const out = {innerHTML: ''};
const cta = {hidden: true, querySelector() { return null; }};
const elements = {'br-form': form, 'br-out': out, 'br-cta': cta};
const context = {
  console,
  document: {
    readyState: 'complete',
    getElementById(id) {
      if (!elements[id]) throw new Error('missing element #' + id);
      return elements[id];
    },
  },
};
context.window = context;
vm.createContext(context);
vm.runInContext(fs.readFileSync('assets/tax_engine_data.js', 'utf8'), context);
vm.runInContext(fs.readFileSync('assets/tax_engine.js', 'utf8'), context);
vm.runInContext(dictionary, context);
vm.runInContext(boot, context);
if (typeof form.submit !== 'function') throw new Error('submit handler not bound');
form.submit({preventDefault() {}});
setTimeout(() => {
  const match = out.innerHTML.match(/<p class="br-save">([^<]*)<\/p>/);
  if (!match) throw new Error('missing savings presentation: ' + out.innerHTML);
  const expected = context.window.BR_I18N.no_measurable_save;
  if (!expected || match[1] !== expected) {
    throw new Error('expected localized no-measurable-saving state ' + expected + ', got: ' + match[1]);
  }
  console.log(process.argv[3] + ' ' + out.innerHTML);
}, 0);
"""


class BezugsrechnerSavingsTest(unittest.TestCase):
    def test_non_positive_saving_shows_localized_message_in_all_locales(self):
        for lang, relative in PAGES.items():
            with self.subTest(lang=lang):
                with tempfile.TemporaryDirectory(prefix="br-savings-") as tmp:
                    harness = Path(tmp) / "harness.js"
                    harness.write_text(NODE_RUN, encoding="utf-8")
                    run = subprocess.run(
                        ["node", str(harness), str(ROOT / relative), lang],
                        cwd=ROOT,
                        text=True,
                        capture_output=True,
                        timeout=20,
                    )
                    self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                    self.assertTrue(run.stdout.startswith(lang + " "), run.stdout)
                    self.assertIn(EXPECTED[lang], run.stdout)
                    self.assertNotRegex(run.stdout, r"br-save[^<]*CHF\s*-")
                    print(run.stdout, end="")


if __name__ == "__main__":
    unittest.main(verbosity=2)
