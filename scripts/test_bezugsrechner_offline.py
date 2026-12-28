#!/usr/bin/env python3
"""Capital-benefits engine-offline fallback regression (t_6336a11a).

Executes the actual inline JavaScript shipped by all four bezugsrechner pages
in a minimal VM DOM with TaxEngine unavailable.  Run:
python3 scripts/test_bezugsrechner_offline.py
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
    "de": "Der Steuer-Service ist vorübergehend nicht verfügbar. Bitte versuchen Sie es später erneut.",
    "en": "The tax service is temporarily unavailable. Please try again later.",
    "fr": "Le service fiscal est temporairement indisponible. Veuillez réessayer plus tard.",
    "it": "Il servizio fiscale è temporaneamente non disponibile. Riprova più tardi.",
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
  amount: {value: '200000'},
  n: {value: '3'},
  canton: {value: 'ZH'},
  submit: null,
  addEventListener(type, handler) { if (type === 'submit') this.submit = handler; },
};
const out = {innerHTML: ''};
const cta = {hidden: true, querySelector() { return null; }};
const elements = {'br-form': form, 'br-out': out, 'br-cta': cta};
const context = {
  window: {TaxEngine: undefined},
  document: {
    readyState: 'complete',
    getElementById(id) {
      if (!elements[id]) throw new Error('missing element #' + id);
      return elements[id];
    },
  },
};
vm.createContext(context);
vm.runInContext(dictionary, context);
vm.runInContext(boot, context);
if (typeof form.submit !== 'function') throw new Error('submit handler not bound');
form.submit({preventDefault() {}});
setTimeout(() => {
  const message = context.window.BR_I18N.engine_offline;
  if (!message || !out.innerHTML.includes(message)) {
    throw new Error('missing localized engine_offline message: ' + out.innerHTML);
  }
  if (out.innerHTML.includes('Engine offline')) {
    throw new Error('hard-coded English fallback remains: ' + out.innerHTML);
  }
  console.log(process.argv[3] + ' ' + out.innerHTML);
}, 0);
"""


class BezugsrechnerOfflineTest(unittest.TestCase):
    def test_engine_offline_fallback_is_localized_in_all_four_locales(self):
        for lang, relative in PAGES.items():
            with self.subTest(lang=lang):
                with tempfile.TemporaryDirectory(prefix="br-offline-") as tmp:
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
                    print(run.stdout, end="")


if __name__ == "__main__":
    unittest.main(verbosity=2)
