#!/usr/bin/env python3
"""Regression tests for /track origin and per-IP abuse controls."""

import http.client
import json
import os
import tempfile
import threading
import unittest
from unittest import mock

import lead_server


class TrackSecurityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tempdir = tempfile.TemporaryDirectory()
        cls.analytics = os.path.join(cls.tempdir.name, "analytics.jsonl")
        cls.analytics_patch = mock.patch.object(
            lead_server, "ANALYTICS", cls.analytics
        )
        cls.analytics_patch.start()
        cls.server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.analytics_patch.stop()
        cls.tempdir.cleanup()

    def setUp(self):
        lead_server.reset_rate_limits()
        if os.path.exists(self.analytics):
            os.remove(self.analytics)

    def tearDown(self):
        lead_server.reset_rate_limits()

    def get_track(self, origin=None, ip="192.0.2.10"):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        headers = {"CF-Connecting-IP": ip}
        if origin is not None:
            headers["Origin"] = origin
        try:
            connection.request("GET", "/track?p=/index.html", headers=headers)
            response = connection.getresponse()
            body = response.read().decode()
            response_headers = dict(response.getheaders())
            return response.status, body, response_headers
        finally:
            connection.close()

    def test_cross_origin_track_is_rejected_without_writing(self):
        status, body, _ = self.get_track(origin="https://evil.example")
        self.assertEqual(status, 403)
        self.assertEqual(json.loads(body), {"error": "request rejected"})
        self.assertFalse(os.path.exists(self.analytics))

    def test_allowed_origin_track_is_limited_per_ip(self):
        responses = [
            self.get_track(origin="https://steuerberatung.ch", ip="198.51.100.9")[0]
            for _ in range(61)
        ]
        self.assertEqual(responses, [204] * 60 + [429])
        with open(self.analytics, encoding="utf-8") as analytics:
            self.assertEqual(sum(1 for _ in analytics), 60)

    def test_other_ip_has_an_independent_track_limit(self):
        first = [
            self.get_track(origin="https://steuerberatung.ch", ip="198.51.100.9")[0]
            for _ in range(61)
        ]
        second = self.get_track(origin="https://steuerberatung.ch", ip="203.0.113.7")[0]
        self.assertEqual(first, [204] * 60 + [429])
        self.assertEqual(second, 204)


if __name__ == "__main__":
    unittest.main()
