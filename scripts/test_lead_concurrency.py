#!/usr/bin/env python3
"""Concurrency regressions for the lead server (t_03ffa0b6).

Run: python3 scripts/test_lead_concurrency.py
"""
import http.client
import json
import threading
import time
import unittest
from unittest import mock

import lead_server


def delayed(value):
    def notify(*args, **kwargs):
        time.sleep(0.8)
        return value
    return notify


class LeadConcurrencyTest(unittest.TestCase):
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
            side_effect=lambda lead: {"ts": "test", **lead},
        ).start()
        self.auto_reply = mock.patch.object(
            lead_server, "auto_reply", side_effect=delayed(True)).start()
        self.notify_email = mock.patch.object(
            lead_server, "notify_email", side_effect=delayed(True)).start()
        self.notify_telegram = mock.patch.object(
            lead_server, "notify_telegram", side_effect=delayed(True)).start()
        self.tax_calc = mock.patch.object(
            lead_server, "tax_calc",
            return_value={"ok": True, "total": 10236},
        ).start()

    def tearDown(self):
        mock.patch.stopall()
        lead_server.reset_rate_limits()

    def request(self, method, path, payload=None, index=1):
        started = time.monotonic()
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5)
        headers = {"CF-Connecting-IP": "203.0.113.%d" % index}
        body = None
        if payload is not None:
            body = json.dumps(payload)
            headers.update({
                "Content-Type": "application/json",
                "Origin": "https://steuerberatung.ch",
            })
        try:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            raw = response.read().decode()
            return response.status, json.loads(raw), time.monotonic() - started
        finally:
            connection.close()

    def test_delayed_notifications_do_not_block_health_tax_or_lead(self):
        lead = {
            "name": "Anna Muster",
            "email": "anna@steuerberatung.ch",
            "canton": "ZH",
            "situation": "Anfrage mit Einwilligung",
            "message": "Ein konkreter Sachverhalt zur Steuererklarung.",
            "lang": "de",
            "page": "/kontakt.html",
            "company": "",
            "consent": True,
        }
        results = {}
        threads = []

        def run_lead():
            results["lead"] = self.request(
                "POST", "/api/lead", lead, index=1)

        def run_tax():
            results["tax"] = self.request(
                "POST", "/api/tax", {"loc": 430300000}, index=2)

        def run_health():
            time.sleep(0.15)
            results["health"] = self.request("GET", "/health", index=3)

        for target in (run_lead, run_tax, run_health):
            thread = threading.Thread(target=target)
            thread.start()
            threads.append(thread)
        for thread in threads:
            thread.join(5)

        self.assertFalse(any(thread.is_alive() for thread in threads))
        lead_status, lead_body, _ = results["lead"]
        tax_status, tax_body, _ = results["tax"]
        health_status, health_body, health_elapsed = results["health"]
        self.assertEqual(lead_status, 200, lead_body)
        self.assertTrue(lead_body["ok"], lead_body)
        self.assertEqual(tax_status, 200, tax_body)
        self.assertTrue(tax_body["ok"], tax_body)
        self.assertEqual(health_status, 200, health_body)
        self.assertTrue(health_body["ok"], health_body)
        self.assertLess(health_elapsed, 0.25)
        self.storage.assert_called_once()


if __name__ == "__main__":
    unittest.main()
