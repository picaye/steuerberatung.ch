#!/usr/bin/env python3
"""Browser-behavior regression tests for the four Säule-3a calculator pages.

The tests execute the actual inline JavaScript shipped by each locale page in a
minimal VM DOM. They cover t_5648a651 (localized successful results),
t_8032e1d5 (above-cap rejection) and t_d7c25d82 (live-region semantics).

Run: python3 scripts/test_a3_regressions.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PAGES = {
    "de": "3a-rechner.html",
    "en": "en/3a-rechner.html",
    "fr": "fr/3a-rechner.html",
    "it": "it/3a-rechner.html",
}

NODE_RUN = r"""
const fs = require('fs');
const vm = require('vm');
(async () => {
const page = process.argv[2];
const html = fs.readFileSync(page, 'utf8');
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)]
  .map(match => match[1]);
const dictionary = blocks.find(text => text.includes('window.A3_I18N='));
const boot = blocks.find(text => text.includes("document.getElementById('a3-form')"));
if (!dictionary || !boot) throw new Error('missing A3 dictionary or boot script');

const form = {
  income: {value: '95000'},
  fortune: {value: '80000'},
  contrib: {value: '7258'},
  pension: {value: 'with'},
  submit: null,
  addEventListener(type, handler) { if (type === 'submit') this.submit = handler; },
};
const locInput = {value: 'Zürich', addEventListener() {}};
const list = {hidden: true, innerHTML: '', addEventListener() {}};
const out = {innerHTML: '', role: null, ariaLive: null};
const cta = {hidden: true};
const elements = {
  'a3-form': form,
  'a3-loc': locInput,
  'a3-loc-list': list,
  'a3-out': out,
  'a3-cta': cta,
};
const fetchCalls = [];
const context = {
  window: {
    TAX_LOCATIONS: [{id: 430300000, city: 'Zürich', zip: '8001', canton: 'ZH'}],
    LEAD_ENDPOINT: 'https://lead.steuerberatung.ch',
  },
  document: {
    readyState: 'complete',
    getElementById(id) {
      if (!elements[id]) throw new Error('missing element #' + id);
      return elements[id];
    },
  },
  fetch: async (url, options) => {
    const body = JSON.parse(options.body);
    fetchCalls.push(body.taxable);
    if (mode === 'upstream') {
      return {ok: false, status: 502, json: async () => ({})};
    }
    return {
      ok: true,
      json: async () => ({ok: true, tax: {total: body.taxable === 95000 ? 10000 : 8000}}),
    };
  },
};
vm.createContext(context);
vm.runInContext(dictionary, context);
vm.runInContext(boot, context);
if (typeof form.submit !== 'function') throw new Error('submit handler not bound');
const originalSubmit = form.submit;
let submitCalls = 0;
form.submit = function(event) { submitCalls += 1; return originalSubmit.call(form, event); };
const mode = process.argv[3] || 'labels';
if (mode === 'labels') {
  form.submit({preventDefault() {}});
  await new Promise(resolve => setTimeout(resolve, 0));
}
const labels = context.window.A3_I18N;
const expectedLabels = {
  de: {
    without: 'Steuern ohne 3a',
    with3a: 'Steuern mit 3a',
    saved: 'Ersparnis',
    rate: 'Effizienz',
    note: 'Die Ergebnisse sind Richtwerte; massgebend ist die Steuererklärung.',
  },
  en: {
    without: 'Taxes without 3a',
    with3a: 'Taxes with 3a',
    saved: 'Savings',
    rate: 'Efficiency',
    note: 'Results are estimates; the tax return is authoritative.',
  },
  fr: {
    without: 'Impôts sans pilier 3a',
    with3a: 'Impôts avec pilier 3a',
    saved: 'Économie',
    rate: 'Rentabilité',
    note: 'Les résultats sont des estimations ; la déclaration fiscale fait foi.',
  },
  it: {
    without: 'Imposte senza 3a',
    with3a: 'Imposte con 3a',
    saved: 'Risparmio',
    rate: 'Rendimento',
    note: 'I risultati sono stime; la dichiarazione fiscale fa fede.',
  },
};
if (mode === 'labels') {
  for (const [key, expected] of Object.entries(expectedLabels[process.argv[4]])) {
    if (labels[key] !== expected) {
      throw new Error(`${process.argv[4]}: ${key}=${JSON.stringify(labels[key])}, want ${JSON.stringify(expected)}`);
    }
    if (!out.innerHTML.includes(expected)) {
      throw new Error(`${process.argv[4]}: rendered output lacks ${key}: ${out.innerHTML}`);
    }
  }
  for (const raw of ['>without</h3>', '>with3a</h3>', '>saved</h3>', '>rate:', '>note</p>']) {
    if (out.innerHTML.includes(raw)) {
      throw new Error(`${process.argv[4]}: raw translation key ${raw} remains: ${out.innerHTML}`);
    }
  }
  if (fetchCalls.length !== 2) throw new Error('successful calculation did not render');
  if (elements['a3-cta'].hidden !== false) throw new Error('lead CTA was not revealed after successful calculation');
  console.log('RENDERED ' + process.argv[4] + ' ' + out.innerHTML);
} else if (mode === 'upstream') {
  form.submit({preventDefault() {}});
  await new Promise(resolve => setTimeout(resolve, 0));
  if (fetchCalls.length !== 2) throw new Error('502 response did not submit two upstream calls');
  if (!labels.upstream_err || !out.innerHTML.includes(labels.upstream_err)) {
    throw new Error('502 response did not render upstream_err: ' + out.innerHTML);
  }
  if (out.innerHTML.includes(labels.err)) {
    throw new Error('502 response still renders the validation message: ' + out.innerHTML);
  }
  console.log('UPSTREAM ' + process.argv[4] + ' ' + out.innerHTML);
} else if (mode === 'cap') {
  const contrib = process.argv[5];
  const pension = process.argv[6];
  const outcome = process.argv[7];
  form.contrib.value = contrib;
  form.pension.value = pension;
  form.submit({preventDefault() {}});
  await new Promise(resolve => setTimeout(resolve, 0));
  if (outcome === 'accept') {
    if (fetchCalls.length !== 2) throw new Error(`${pension} cap accepted only ${fetchCalls.length} upstream calls; submitCalls=${submitCalls}`);
    if (!out.innerHTML.includes('a3-grid')) throw new Error('cap boundary rendered an error: ' + out.innerHTML);
    console.log(`ACCEPTED ${process.argv[4]} ${pension} ${contrib}`);
  } else if (outcome === 'reject') {
    if (fetchCalls.length !== 0) throw new Error(`above-cap ${pension} submitted ${fetchCalls.length} upstream calls`);
    if (form.contrib.value !== contrib) throw new Error('entered contribution changed');
    if (out.innerHTML.includes('a3-grid')) throw new Error('above-cap rendered success: ' + out.innerHTML);
    if (!labels.over_cap || !out.innerHTML.includes(labels.over_cap)) {
      throw new Error('missing localized over_cap error: ' + out.innerHTML);
    }
    console.log(`REJECTED ${process.argv[4]} ${pension} ${contrib} ${out.innerHTML}`);
  } else {
    throw new Error('unknown cap outcome ' + outcome);
  }
} else {
  throw new Error('unknown mode ' + mode);
}
})().catch(error => {
  console.error(error && error.stack || error);
  process.exitCode = 1;
});
"""

OVER_CAP_CASES = {
    "de": "Der Beitrag überschreitet den Höchstdetail; geben Sie einen gültigen Beitrag ein.",
    "en": "The contribution exceeds the maximum; enter a valid contribution.",
    "fr": "La cotisation dépasse le plafond ; saisissez une cotisation valide.",
    "it": "Il contributo supera il massimale; inserisci un contributo valido.",
}

UPSTREAM_CASES = {
    "de": "Der Steuer-Service ist vorübergehend nicht verfügbar. Bitte versuchen Sie es später erneut.",
    "en": "The tax service is temporarily unavailable. Please try again later.",
    "fr": "Le service fiscal est temporairement indisponible. Veuillez réessayer plus tard.",
    "it": "Il servizio fiscale è temporaneamente non disponibile. Riprova più tardi.",
}


class LiveRegionParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.outputs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id") == "a3-out":
            self.outputs.append(attrs)


def run_node(mode, page_key, contrib=None, pension=None, outcome=None):
    with tempfile.TemporaryDirectory(prefix="a3-regression-") as tmp:
        harness = Path(tmp) / "harness.js"
        harness.write_text(NODE_RUN, encoding="utf-8")
        args = ["node", str(harness), str(REPO / PAGES[page_key]), mode, page_key]
        if mode == "cap":
            args.extend([contrib, pension, outcome])
        return subprocess.run(args, cwd=REPO, text=True, capture_output=True, timeout=20)


class A3LocalizationTest(unittest.TestCase):
    def test_successful_result_labels_are_localized_in_all_four_locales(self):
        for lang in PAGES:
            with self.subTest(lang=lang):
                run = run_node("labels", lang)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                print(run.stdout, end="")


class A3ContributionCapTest(unittest.TestCase):
    CASES = (
        ("with", "7258", "accept"),
        ("with", "7259", "reject"),
        ("no", "19000", "accept"),
        ("no", "19001", "reject"),
    )

    def test_cap_boundaries_accept_and_above_cap_rejects_in_all_locales(self):
        for lang in PAGES:
            for pension, contrib, outcome in self.CASES:
                key = f"{lang}-{pension}-{contrib}-{outcome}"
                with self.subTest(key=key):
                    run = run_node("cap", lang, contrib, pension, outcome)
                    self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                    if outcome == "reject":
                        self.assertIn(OVER_CAP_CASES[lang], run.stdout)
                    print(run.stdout, end="")


class A3UpstreamErrorTest(unittest.TestCase):
    def test_502_uses_a_distinct_localized_message_in_all_four_locales(self):
        for lang in PAGES:
            with self.subTest(lang=lang):
                run = run_node("upstream", lang)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn(UPSTREAM_CASES[lang], run.stdout)
                self.assertNotIn("Bitte gültigen Betrag", run.stdout)
                self.assertNotIn("Please enter a valid whole-number amount", run.stdout)
                self.assertNotIn("Veuillez saisir un montant valide", run.stdout)
                self.assertNotIn("Inserisci un importo valido", run.stdout)
                print(run.stdout, end="")


class A3LiveRegionTest(unittest.TestCase):
    def test_result_and_error_container_is_a_polite_live_region(self):
        for lang, relative in PAGES.items():
            with self.subTest(lang=lang):
                parser = LiveRegionParser()
                parser.feed((REPO / relative).read_text(encoding="utf-8"))
                self.assertEqual(len(parser.outputs), 1)
                attrs = parser.outputs[0]
                self.assertEqual(attrs.get("role"), "status")
                self.assertEqual(attrs.get("aria-live"), "polite")


if __name__ == "__main__":
    unittest.main(verbosity=2)
