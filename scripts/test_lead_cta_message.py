#!/usr/bin/env python3
"""Regression coverage for optional calculator CTA messages (t_01023cf1).

The UI contract is optional message fields on all 12 calculator pages. The
shared lead-cta client marks those submissions with source=lead-cta; the server
accepts an empty message only on that path. Non-empty generic/short messages and
all non-CTA forms retain the original anti-spam validation.

Run: python3 scripts/test_lead_cta_message.py
"""
import http.client
import json
import re
import threading
import unittest
from pathlib import Path
from unittest import mock

import lead_server

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("de", "en", "fr", "it")
CALCULATORS = ("rechner.html", "3a-rechner.html", "bezugsrechner.html")
ORIGIN = "https://steuerberatung.ch"


def lead_payload(lang="de", calculator="rechner.html", **changes):
    prefix = "" if lang == "de" else lang + "/"
    value = {
        "name": "Anna Muster",
        "email": "anna-{}-{}@steuerberatung.ch".format(lang, calculator),
        "canton": "ZH",
        "situation": "Anfrage mit Einwilligung",
        "message": "",
        "lang": lang,
        "page": "/" + prefix + calculator,
        "company": "",
        "consent": True,
        "source": "lead-cta",
    }
    value.update(changes)
    return value


class LeadCtaMessageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        lead_server.reset_rate_limits()
        self.storage = mock.patch.object(
            lead_server, "store_lead",
            side_effect=lambda lead: {"ts": "test", **lead}).start()
        self.auto_reply = mock.patch.object(
            lead_server, "auto_reply", return_value=True).start()
        self.notify_email = mock.patch.object(
            lead_server, "notify_email", return_value=True).start()
        self.notify_telegram = mock.patch.object(
            lead_server, "notify_telegram", return_value=True).start()

    def tearDown(self):
        mock.patch.stopall()
        lead_server.reset_rate_limits()

    def post(self, payload, index):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5)
        headers = {
            "Content-Type": "application/json",
            "Origin": ORIGIN,
            "CF-Connecting-IP": "198.51.100.%d" % (index % 200),
        }
        try:
            connection.request(
                "POST", "/api/lead", body=json.dumps(payload), headers=headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_empty_cta_submit_is_accepted_in_all_locales_and_calculators(self):
        for index, (lang, calculator) in enumerate(
                (lang, calculator) for lang in LOCALES for calculator in CALCULATORS):
            with self.subTest(lang=lang, calculator=calculator):
                self.storage.reset_mock()
                status, body = self.post(lead_payload(lang, calculator), index)
                self.assertEqual(status, 200, body)
                self.assertTrue(body["ok"], body)
                self.storage.assert_called_once()
                saved = self.storage.call_args[0][0]
                self.assertEqual(saved["message"], "")
                self.assertEqual(saved["lang"], lang)
                self.assertEqual(saved["page"], "/" + ("" if lang == "de" else lang + "/") + calculator)

    def test_nonempty_cta_message_still_stores(self):
        payload = lead_payload(message="Bitte prüfen Sie die Steuererklärung.")
        saved = lead_server.validate_lead(payload)
        self.assertEqual(saved["message"], "Bitte prüfen Sie die Steuererklärung.")

    def test_short_and_generic_cta_messages_remain_rejected(self):
        for message in ("test", "hello", "x" * 11):
            with self.subTest(message=message):
                with self.assertRaises(lead_server._InvalidInput) as caught:
                    lead_server.validate_lead(
                        lead_payload(message=message, source="lead-cta"))
                self.assertEqual(caught.exception.message,
                                 "message must contain a real enquiry")

    def test_contact_and_legacy_cta_clients_still_require_a_message(self):
        for changes in (
                {"source": None, "page": "/kontakt.html"},
                {"source": ""},
        ):
            payload = lead_payload(**changes)
            with self.subTest(changes=changes):
                with self.assertRaises(lead_server._InvalidInput) as caught:
                    lead_server.validate_lead(payload)
                self.assertEqual(caught.exception.message,
                                 "message must contain a real enquiry")

    def test_non_string_message_is_rejected(self):
        with self.assertRaises(lead_server._InvalidInput):
            lead_server.validate_lead(lead_payload(message=True, source="lead-cta"))

    def test_shared_cta_client_marks_its_submission_source(self):
        text = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
        self.assertEqual(text.count('source: "lead-cta"'), 1)
        self.assertIn("message: field(\"message\"),", text)

    def test_all_12_calculator_templates_keep_the_optional_contract(self):
        checked = 0
        for lang in LOCALES:
            for calculator in CALCULATORS:
                relative = calculator if lang == "de" else lang + "/" + calculator
                text = (ROOT / relative).read_text(encoding="utf-8")
                form = re.search(
                    r'<form class="lead-cta-form".*?</form>', text, re.S)
                self.assertIsNotNone(form, relative)
                textarea = re.search(r"<textarea\b[^>]*>", form.group(0), re.S)
                self.assertIsNotNone(textarea, relative)
                tag = textarea.group(0)
                self.assertIn('name="message"', tag, relative)
                self.assertNotIn("required", tag, relative)
                self.assertTrue(
                    "optional" in tag.lower() or "facultatif" in tag.lower()
                    or "facoltativo" in tag.lower(), relative)
                checked += 1
        self.assertEqual(checked, 12)


if __name__ == "__main__":
    unittest.main()
