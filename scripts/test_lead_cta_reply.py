#!/usr/bin/env python3
"""Source-aware lead acknowledgement regression (t_4db8591e).

Run: python3 scripts/test_lead_cta_reply.py
"""
import http.client
import json
import threading
import unittest
from unittest import mock

import lead_server


LOCALES = ("de", "en", "fr", "it")
ORIGIN = "https://steuerberatung.ch"
CTA_SUBJECTS = {
    "de": "Ihre Steuer-Anfrage bei steuerberatung.ch",
    "en": "Your tax enquiry at steuerberatung.ch",
    "fr": "Votre demande fiscale sur steuerberatung.ch",
    "it": "La Sua richiesta fiscale su steuerberatung.ch",
}
ADVERTISING_SUBJECTS = {
    "de": "Ihre Werbeanfrage bei steuerberatung.ch",
    "en": "Your advertising enquiry at steuerberatung.ch",
    "fr": "Votre demande de publicité sur steuerberatung.ch",
    "it": "La Sua richiesta pubblicitaria su steuerberatung.ch",
}
FORBIDDEN_CTA_TERMS = {
    "de": ("werbung", "advert", "mindestbudget", "mindestlaufzeit", "platzierung"),
    "en": ("advertis", "minimum budget", "minimum term", "placement"),
    "fr": ("publicit", "budget minimal", "durée minimale", "placement"),
    "it": ("pubblicit", "budget minimo", "durata minima", "piccol"),
}


def lead_payload(lang, source, **changes):
    prefix = "" if lang == "de" else lang + "/"
    value = {
        "name": "Anna Muster",
        "email": "anna-{}-{}@steuerberatung.ch".format(source or "legacy", lang),
        "canton": "ZH",
        "situation": "Anfrage mit Einwilligung",
        "message": "",
        "lang": lang,
        "page": "/" + prefix + "rechner.html",
        "company": "",
        "consent": True,
        "source": source,
    }
    value.update(changes)
    return value


class LeadCtaReplyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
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
        self.send_mail = mock.patch.object(
            lead_server, "_send_mail", return_value=True).start()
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
            "CF-Connecting-IP": "192.0.2.%d" % index,
        }
        try:
            connection.request(
                "POST", "/api/lead", body=json.dumps(payload), headers=headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_source_preservation_and_locale_replies(self):
        index = 0
        for lang in LOCALES:
            for source in ("lead-cta", "advertising"):
                index += 1
                self.storage.reset_mock()
                self.send_mail.reset_mock()
                payload = lead_payload(lang, source)
                if source == "advertising":
                    payload["message"] = "Eine konkrete Werbe-Anfrage mit klaren Konditionen."
                status, body = self.post(payload, index)
                self.assertEqual(status, 200, body)
                self.assertTrue(body["ok"], body)
                saved = self.storage.call_args[0][0]
                self.assertEqual(saved.get("source", ""), source)
                self.send_mail.assert_called_once()
                subject = self.send_mail.call_args[0][1]
                reply = self.send_mail.call_args[0][2].lower()
                if source == "lead-cta":
                    self.assertEqual(subject, CTA_SUBJECTS[lang])
                    for forbidden in FORBIDDEN_CTA_TERMS[lang]:
                        self.assertNotIn(forbidden, reply)
                else:
                    self.assertEqual(subject, ADVERTISING_SUBJECTS[lang])
                    self.assertNotEqual(subject, CTA_SUBJECTS[lang])

        index += 1
        self.storage.reset_mock()
        self.send_mail.reset_mock()
        legacy = lead_payload("de", None, message="Eine konkrete Steueranfrage.")
        del legacy["source"]
        status, body = self.post(legacy, index)
        self.assertEqual(status, 200, body)
        self.assertEqual(self.storage.call_args[0][0].get("source", ""), "")
        self.assertEqual(
            self.send_mail.call_args[0][1], ADVERTISING_SUBJECTS["de"])


if __name__ == "__main__":
    unittest.main()
