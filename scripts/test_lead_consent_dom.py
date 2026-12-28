#!/usr/bin/env python3
"""Browser-like regression coverage for generated lead consent controls (t_89d081e5).

The fixture DOM is parsed from the real contact, advertising and generated CTA
HTML, then executed against the real assets/app.js in a small Node DOM shim.
This catches both sides of the regression: duplicate/unnamed existing controls
and generated notices without a localized privacy-policy link.

Run: python3 scripts/test_lead_consent_dom.py
"""
import copy
import json
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "scripts" / "lead_consent_dom_harness.js"
LOCALES = ("de", "en", "fr", "it")
A3_SITUATIONS = {
    "de": "Säule 3a",
    "en": "Pillar 3a",
    "fr": "Pilier 3a",
    "it": "Pilastro 3a",
}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class DomParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.roots = []
        self.forms = []

    def _append(self, tag, attrs):
        node = {"tag": tag, "attrs": dict(attrs), "children": [], "text": ""}
        if self.stack:
            self.stack[-1]["children"].append(node)
        else:
            self.roots.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._append(tag, attrs)
        if tag == "form":
            self.forms.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._append(tag, attrs)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if self.stack:
            self.stack[-1]["text"] += data


def descendants(node):
    for child in node["children"]:
        yield child
        yield from descendants(child)


def is_lead_form(node):
    classes = node["attrs"].get("class", "").split()
    return node["tag"] == "form" and (
        node["attrs"].get("id") == "lead-form" or "lead-cta-form" in classes)


def load_forms(path):
    parser = DomParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    forms = [form for form in parser.forms if is_lead_form(form)]
    if len(forms) != 1:
        raise AssertionError("%s: expected one lead form, found %d" % (path, len(forms)))
    return copy.deepcopy(forms[0])


def page(lang, kind):
    if kind == "kontakt":
        relative = "kontakt.html" if lang == "de" else "%s/kontakt.html" % lang
    elif kind == "werbung":
        relative = "werbung.html" if lang == "de" else "%s/werbung.html" % lang
    elif kind == "3a":
        relative = "3a-rechner.html" if lang == "de" else "%s/3a-rechner.html" % lang
    else:
        relative = "rechner.html" if lang == "de" else "%s/rechner.html" % lang
    return ROOT / relative


def duplicate_first_consent(form):
    for label in [n for n in descendants(form) if n["tag"] == "label"]:
        if any(n["tag"] == "input" and n["attrs"].get("type") == "checkbox"
               for n in descendants(label)):
            form["children"].append(copy.deepcopy(label))
            return form
    raise AssertionError("fixture has no consent label to duplicate")


def with_newsletter_checkbox(form):
    consent_label = None
    for label in descendants(form):
        if label["tag"] != "label":
            continue
        if any(n["tag"] == "input" and n["attrs"].get("type") == "checkbox"
               for n in descendants(label)):
            consent_label = label
            break
    if consent_label is None:
        raise AssertionError("fixture has no consent label")
    newsletter = copy.deepcopy(consent_label)
    newsletter_inputs = [n for n in descendants(newsletter) if n["tag"] == "input"]
    newsletter["attrs"]["class"] = "newsletter"
    newsletter["text"] = "Newsletter"
    for node in newsletter_inputs:
        node["attrs"] = {
            "type": "checkbox", "id": "newsletter", "name": "newsletter",
            "value": "yes", "class": "newsletter-input",
        }
    newsletter["children"] = newsletter_inputs
    form["children"].append(newsletter)
    return form


def without_policy_links(form):
    for label in [n for n in descendants(form) if n["tag"] == "label"]:
        for child in label["children"]:
            if child["tag"] == "a":
                label["children"].remove(child)
    return form


class LeadConsentDomTest(unittest.TestCase):
    def run_case(self, lang, form):
        fixture = {"lang": lang, "forms": [form]}
        result = subprocess.run(
            ["node", str(HARNESS)], input=json.dumps(fixture), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)[0]

    def assert_single_linked_control(self, case, form):
        self.assertEqual(len(case["checkboxes"]), 1, case)
        consent = case["checkboxes"][0]
        self.assertEqual(consent["name"], "consent", case)
        self.assertTrue(consent["required"], case)
        self.assertEqual(consent["label"]["href"], "datenschutz.html", case)
        self.assertTrue(consent["label"]["text"].strip(), case)

    def test_contact_and_advertising_reuse_one_named_linked_control(self):
        for lang in LOCALES:
            for kind in ("kontakt", "werbung"):
                with self.subTest(lang=lang, kind=kind):
                    case = self.run_case(lang, load_forms(page(lang, kind)))
                    self.assert_single_linked_control(case, load_forms(page(lang, kind)))

    def test_generated_ctas_have_one_named_linked_control(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                form = load_forms(page(lang, "cta"))
                self.assert_single_linked_control(self.run_case(lang, form), form)

    def test_a3_ctas_have_localized_consent_and_submit_handler(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                form = load_forms(page(lang, "3a"))
                self.assertEqual(form["attrs"].get("data-situation"), A3_SITUATIONS[lang])
                case = self.run_case(lang, form)
                self.assert_single_linked_control(case, form)
                self.assertEqual(case["submit_listeners"], 1)

    def test_duplicate_controls_are_reduced_to_one_linked_control(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                form = duplicate_first_consent(load_forms(page(lang, "kontakt")))
                self.assert_single_linked_control(self.run_case(lang, form), form)

    def test_newsletter_checkbox_survives_consent_normalization(self):
        for lang in LOCALES:
            for kind in ("kontakt", "werbung"):
                with self.subTest(lang=lang, kind=kind):
                    form = with_newsletter_checkbox(load_forms(page(lang, kind)))
                    case = self.run_case(lang, form)
                    self.assertEqual(len(case["checkboxes"]), 2, case)
                    consent, newsletter = case["checkboxes"]
                    self.assertEqual(consent["name"], "consent", case)
                    self.assertTrue(consent["required"], case)
                    self.assertEqual(consent["label"]["href"], "datenschutz.html", case)
                    self.assertTrue(consent["label"]["text"].strip(), case)
                    self.assertEqual(newsletter["name"], "newsletter", case)
                    self.assertEqual(newsletter["type"], "checkbox", case)
                    self.assertFalse(newsletter["required"], case)
                    self.assertEqual(newsletter["label"]["text"], "Newsletter", case)

    def test_missing_policy_link_is_repaired(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                form = without_policy_links(load_forms(page(lang, "werbung")))
                self.assert_single_linked_control(self.run_case(lang, form), form)


if __name__ == "__main__":
    unittest.main()
