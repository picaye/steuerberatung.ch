#!/usr/bin/env python3
"""Consent evidence and lead-form regression tests (t_f20bcbd3).

Run: python3 scripts/test_lead_consent.py
"""
import datetime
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


def payload(lang="de", **changes):
    value = {
        "name": "Anna Muster",
        "email": "anna-{}@steuerberatung.ch".format(lang),
        "canton": "ZH",
        "situation": "Anfrage mit Einwillung",
        "message": "Ein konkreter Sachverhalt zur Steuererklarung.",
        "lang": lang,
        "page": "/kontakt.html",
        "company": "",
        "consent": True,
    }
    value.update(changes)
    return value


class ConsentValidationTest(unittest.TestCase):
    def test_all_four_locales_accept_true_and_record_utc(self):
        for lang in LOCALES:
            with self.subTest(lang=lang):
                saved = lead_server.validate_lead(payload(lang))
                self.assertIs(saved["consent"], True)
                self.assertTrue(saved["consent_ts"].endswith("+00:00"))
                datetime.datetime.fromisoformat(saved["consent_ts"])

    def test_all_four_locales_reject_missing_and_false(self):
        for lang in LOCALES:
            for value in ("__missing__", False, "true", 1, None):
                with self.subTest(lang=lang, value=value):
                    data = payload(lang)
                    if value == "__missing__":
                        data.pop("consent")
                    else:
                        data["consent"] = value
                    with self.assertRaises(lead_server._InvalidInput) as caught:
                        lead_server.validate_lead(data)
                    self.assertEqual(caught.exception.message, "consent required")


class ConsentHttpTest(unittest.TestCase):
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
            lead_server, "store_lead", side_effect=lambda lead: {"ts": "test", **lead}).start()
        self.auto_reply = mock.patch.object(lead_server, "auto_reply", return_value=True).start()
        self.notify_email = mock.patch.object(lead_server, "notify_email", return_value=True).start()
        self.notify_telegram = mock.patch.object(lead_server, "notify_telegram", return_value=True).start()

    def tearDown(self):
        mock.patch.stopall()
        lead_server.reset_rate_limits()

    def post(self, data, index):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5)
        headers = {
            "Content-Type": "application/json",
            "Origin": "https://steuerberatung.ch",
            "CF-Connecting-IP": "198.51.100.%d" % (100 + index),
        }
        try:
            connection.request("POST", "/api/lead", body=json.dumps(data), headers=headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def assert_rejected(self, result):
        status, body = result
        self.assertEqual(status, 400, body)
        self.assertEqual(body, {"error": "consent required"})
        self.storage.assert_not_called()
        self.auto_reply.assert_not_called()
        self.notify_email.assert_not_called()
        self.notify_telegram.assert_not_called()

    def test_all_four_locales_store_true_with_utc(self):
        for index, lang in enumerate(LOCALES):
            status, body = self.post(payload(lang), index)
            self.assertEqual(status, 200, body)
            self.assertTrue(body["ok"])
            saved = self.storage.call_args[0][0]
            self.assertEqual(saved["lang"], lang)
            self.assertIs(saved["consent"], True)
            self.assertTrue(saved["consent_ts"].endswith("+00:00"))

    def test_missing_and_false_reject_all_four_locales_without_side_effects(self):
        cases = []
        for lang in LOCALES:
            missing = payload(lang)
            missing.pop("consent")
            cases.extend((missing, payload(lang, consent=False)))
        for index, data in enumerate(cases):
            with self.subTest(lang=data["lang"], consent=data.get("consent", "<missing>")):
                self.assert_rejected(self.post(data, index))


class ConsentFrontendContractTest(unittest.TestCase):
    def test_both_payload_shapes_send_named_checked_value(self):
        text = (ROOT / "assets/app.js").read_text(encoding="utf-8")
        self.assertEqual(text.count('consent: form.querySelector("[name=consent]").checked'), 2)
        self.assertIn('input.name = "consent";', text)
        self.assertIn('input.required = true;', text)
        self.assertIn('document.querySelectorAll("#lead-form, form.lead-cta-form")', text)
        self.assertEqual(len(re.findall(r'consent: "[^"]+"', text)), 4)

    def test_every_current_lead_page_loads_the_consent_controller(self):
        checked = 0
        for path in ROOT.glob("*.html"):
            text = path.read_text(encoding="utf-8")
            if 'id="lead-form"' in text or 'class="lead-cta-form"' in text:
                self.assertIn("assets/app.js", text, path.name)
                checked += 1
        for locale in LOCALES[1:]:
            for path in (ROOT / locale).glob("*.html"):
                text = path.read_text(encoding="utf-8")
                if 'id="lead-form"' in text or 'class="lead-cta-form"' in text:
                    self.assertIn("assets/app.js", text, "{}/{}".format(locale, path.name))
                    checked += 1
        self.assertEqual(checked, 36)


if __name__ == "__main__":
    unittest.main()
