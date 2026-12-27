#!/usr/bin/env python3
"""Regression tests for public lead-form abuse controls.

The 2026-12-26 probe3 notification was the third of four sequential accepted
submissions with a probe-style name, test.ch address, blank situation/page and
message "test". Each one triggered an auto-reply and an inbox notification.
These tests pin the rejection boundary: rejected input must not be stored and
must not trigger SMTP or Telegram side effects.

Run: python3 scripts/test_lead_security.py
"""
import http.client
import json
import threading
import unittest
from unittest import mock

import lead_server


VALID = {
    "name": "Anna Muster",
    "email": "anna@steuerberatung.ch",
    "canton": "ZH",
    "situation": "Angestellt / Lohn",
    "message": "Ich möchte eine Steuererklärung mit zwei Einkommen prüfen lassen.",
    "lang": "de",
    "page": "/kontakt.html",
    "company": "",
    "consent": True,
}


class LeadSecurityTest(unittest.TestCase):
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

    def post(self, payload, ip="192.0.2.10", origin="https://steuerberatung.ch",
             raw=None, content_type="application/json"):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5)
        body = raw if raw is not None else json.dumps(payload)
        headers = {
            "Content-Type": content_type,
            "Origin": origin,
            "CF-Connecting-IP": ip,
        }
        try:
            connection.request("POST", "/api/lead", body=body, headers=headers)
            response = connection.getresponse()
            response_body = response.read().decode()
            return response.status, json.loads(response_body), dict(response.getheaders())
        finally:
            connection.close()

    def assert_rejected(self, result, status=400):
        actual, body, _ = result
        self.assertEqual(actual, status, body)
        self.assertFalse(body.get("ok"), body)
        self.storage.assert_not_called()
        self.auto_reply.assert_not_called()
        self.notify_email.assert_not_called()
        self.notify_telegram.assert_not_called()

    def test_probe3_is_rejected_without_side_effects(self):
        probe = {
            "name": "probe3", "email": "probe3@test.ch", "canton": "ZH",
            "situation": "", "message": "test", "lang": "de", "page": "",
        }
        self.assert_rejected(self.post(probe))

    def test_probe_name_and_disposable_domain_variants_are_rejected(self):
        cases = [
            dict(VALID, name="probe"),
            dict(VALID, name="test2"),
            dict(VALID, email="probe2@test.ch"),
            dict(VALID, email="probe@example.com"),
        ]
        for index, payload in enumerate(cases):
            with self.subTest(index=index):
                self.assert_rejected(self.post(payload, ip="192.0.2.%d" % (20 + index)))

    def test_blank_or_generic_messages_are_rejected(self):
        cases = [
            dict(VALID, message=""),
            dict(VALID, message="test"),
            dict(VALID, message="hello"),
            dict(VALID, message="x" * 11),
        ]
        for index, payload in enumerate(cases):
            with self.subTest(index=index):
                self.assert_rejected(self.post(payload, ip="192.0.2.%d" % (40 + index)))

    def test_blank_situation_and_bad_language_are_rejected(self):
        self.assert_rejected(self.post(dict(VALID, situation=""), ip="192.0.2.50"))
        self.assert_rejected(self.post(dict(VALID, lang="xx"), ip="192.0.2.51"))

    def test_non_string_fields_are_rejected(self):
        for field, value in (("name", []), ("email", {}), ("message", True),
                             ("situation", 4), ("lang", ["de"])):
            with self.subTest(field=field):
                self.assert_rejected(
                    self.post(dict(VALID, **{field: value}), ip="192.0.2.%d" % (60 + field.__len__())))

    def test_filled_honeypot_is_rejected(self):
        self.assert_rejected(self.post(dict(VALID, company="https://spam.invalid")))

    def test_cross_origin_post_is_rejected(self):
        self.assert_rejected(
            self.post(dict(VALID, ip="192.0.2.70"), origin="https://evil.example"), 403)

    def test_valid_lead_still_stores_and_notifies(self):
        status, body, _ = self.post(VALID)
        self.assertEqual(status, 200, body)
        self.assertTrue(body["ok"])
        self.storage.assert_called_once()
        self.auto_reply.assert_called_once()
        self.notify_email.assert_called_once()
        self.notify_telegram.assert_called_once()
        saved = self.storage.call_args[0][0]
        self.assertEqual(saved["name"], "Anna Muster")
        self.assertIs(saved["consent"], True)
        self.assertTrue(saved["consent_ts"].endswith("+00:00"))
        self.assertNotIn("company", saved)  # fixed schema drops the trap field

    def test_ip_rate_limit_blocks_sequential_probes(self):
        responses = []
        for index in range(6):
            payload = dict(VALID, email="person%d@steuerberatung.ch" % index,
                           message="Anfrage Nummer %d mit einem konkreten Anliegen." % index)
            responses.append(self.post(payload, ip="198.51.100.9")[0])
        self.assertEqual(responses, [200, 200, 200, 200, 200, 429])

    def test_email_rate_limit_blocks_one_mailbox_across_ips(self):
        responses = []
        for index in range(4):
            payload = dict(VALID, message="Anfrage Nummer %d mit einem konkreten Anliegen." % index)
            responses.append(self.post(payload, ip="203.0.113.%d" % index)[0])
        self.assertEqual(responses, [200, 200, 200, 429])

    def test_oversized_body_is_rejected(self):
        self.assert_rejected(self.post(None, raw=json.dumps(dict(VALID, message="x" * 20001))))

    def test_missing_json_content_type_is_rejected(self):
        self.assert_rejected(
            self.post(None, raw=json.dumps(VALID), content_type="text/plain"))


if __name__ == "__main__":
    unittest.main()
