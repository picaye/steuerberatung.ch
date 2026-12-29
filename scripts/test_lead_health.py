#!/usr/bin/env python3
"""Regression test for deployed lead-server build identity (t_2cda3d42)."""
from __future__ import annotations

import http.client
import json
import re
import subprocess
import threading
import unittest

import lead_server


class LeadHealthBuildShaTest(unittest.TestCase):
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
        cls.thread.join(timeout=5)

    def test_health_exposes_full_checkout_sha(self):
        expected = subprocess.check_output(
            ["git", "-C", lead_server.BASE, "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        try:
            connection.request("GET", "/health")
            response = connection.getresponse()
            payload = json.loads(response.read().decode("utf-8"))
        finally:
            connection.close()
        self.assertEqual(response.status, 200)
        self.assertTrue(payload["ok"])
        self.assertRegex(payload["build_sha"], r"^[0-9a-f]{40}$")
        self.assertEqual(payload["build_sha"], expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
