import http.client
import json
import threading
import unittest
import urllib.error
import urllib.parse
from unittest import mock

import lead_server


class InvalidLocationTest(unittest.TestCase):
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

    def post_tax(self, payload, origin=None):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        headers = {"Content-Type": "application/json"}
        if origin is not None:
            headers["Origin"] = origin
        try:
            connection.request(
                "POST",
                "/api/tax",
                body=json.dumps(payload),
                headers=headers,
            )
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def post_loc(self, loc):
        return self.post_tax({"loc": loc})

    def get_loc(self, q="Kaiseraugst"):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        try:
            connection.request("GET", "/api/tax/locations?q=" + q)
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_tax_upstream_failure_returns_503_estimate_only_reason(self):
        with mock.patch.object(
            lead_server, "_estv",
            side_effect=urllib.error.URLError("HTTP Error 403: Forbidden"),
        ):
            status, payload = self.post_tax(
                {"loc": 430300000, "year": 2026, "rel": 1,
                 "confession": "NONE", "children": [], "taxable": 85000,
                 "fortune": 100000},
                origin="https://steuerberatung.ch",
            )
        self.assertEqual(status, 503)
        self.assertEqual(payload["error"], "official_tax_unavailable")
        self.assertIn("estimate-only", payload["detail"])

    def test_locations_upstream_failure_returns_503_estimate_only_reason(self):
        with mock.patch.object(
            lead_server, "_estv",
            side_effect=urllib.error.URLError("HTTP Error 403: Forbidden"),
        ):
            status, payload = self.get_loc()
        self.assertEqual(status, 503)
        self.assertEqual(payload["error"], "official_tax_unavailable")
        self.assertIn("estimate-only", payload["detail"])

    def test_cross_origin_tax_post_is_rejected_before_upstream(self):
        with mock.patch.object(
            lead_server, "tax_calc", return_value={"ok": True, "total": 10236}
        ) as tax_calc:
            status, payload = self.post_tax(
                {"loc": 430300000}, origin="https://evil.example"
            )
        self.assertEqual(status, 403)
        self.assertEqual(payload, {"error": "request rejected"})
        tax_calc.assert_not_called()

    def test_allowlisted_tax_post_passes_the_origin_gate(self):
        with mock.patch.object(
            lead_server, "tax_calc", return_value={"ok": True, "total": 10236}
        ) as tax_calc:
            status, payload = self.post_tax(
                {"loc": 430300000}, origin="https://steuerberatung.ch"
            )
        self.assertEqual(status, 200)
        self.assertTrue(payload["ok"])
        tax_calc.assert_called_once()

    def test_non_numeric_year_returns_invalid_year(self):
        status, payload = self.post_tax(
            {"loc": 430300000, "year": "abc"}
        )
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid year"})

    def test_non_numeric_relationship_returns_invalid_relationship(self):
        status, payload = self.post_tax(
            {"loc": 430300000, "rel": "abc"}
        )
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid relationship"})

    def test_array_child_returns_invalid_children(self):
        status, payload = self.post_tax(
            {"loc": 430300000, "children": [[]]}
        )
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid children"})

    def test_non_numeric_taxable_returns_invalid_taxable(self):
        status, payload = self.post_tax(
            {"loc": 430300000, "taxable": "abc"}
        )
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid taxable income"})

    def test_non_numeric_fortune_returns_invalid_fortune(self):
        status, payload = self.post_tax(
            {"loc": 430300000, "fortune": "abc"}
        )
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid fortune"})

    def test_array_payload_returns_invalid_request(self):
        status, payload = self.post_tax([])
        self.assertEqual(status, 400)
        self.assertEqual(payload, {"error": "invalid request"})

    def test_non_numeric_and_fractional_locs_return_json_400(self):
        for loc in ("abc", "430300000.5"):
            with self.subTest(loc=loc):
                status, payload = self.post_loc(loc)
                self.assertEqual(status, 400)
                self.assertEqual(payload, {"error": "unknown location"})


class TaxLocationsOriginTest(unittest.TestCase):
    """GET /api/tax/locations is a cross-origin ESTV proxy like POST /api/tax.

    The 2026-12-29 live probes returned 200 with official Kaiseraugst
    locations for Origin https://evil.example, so the locations path needs
    the same Origin allowlist gate the tax POST already had.
    """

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

    def get_locations(self, q="Kaiseraugst", origin=None):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=5
        )
        headers = {"User-Agent": "test-lead-server/1"}
        if origin is not None:
            headers["Origin"] = origin
        try:
            connection.request(
                "GET", "/api/tax/locations?" + urllib.parse.urlencode({"q": q}),
                headers=headers,
            )
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_cross_origin_locations_get_is_rejected_before_upstream(self):
        with mock.patch.object(
            lead_server,
            "tax_locations",
            return_value=[{"id": 1, "name": "Kaiseraugst", "canton": "AG"}],
        ) as locations:
            status, payload = self.get_locations(origin="https://evil.example")
        self.assertEqual(status, 403)
        self.assertEqual(payload, {"error": "request rejected"})
        locations.assert_not_called()

    def test_allowlisted_locations_get_passes_the_origin_gate(self):
        with mock.patch.object(
            lead_server,
            "tax_locations",
            return_value=[{"id": 1, "name": "Kaiseraugst", "canton": "AG"}],
        ) as locations:
            status, payload = self.get_locations(
                origin="https://steuerberatung.ch"
            )
        self.assertEqual(status, 200)
        self.assertTrue(payload["ok"])
        self.assertEqual(
            payload["locations"], [{"id": 1, "name": "Kaiseraugst", "canton": "AG"}]
        )
        locations.assert_called_once_with("Kaiseraugst", 2026)

    def test_cross_origin_locations_without_q_is_still_rejected(self):
        # The gate precedes input validation, so a hostile origin cannot use
        # the locations path to probe query handling either.
        with mock.patch.object(lead_server, "tax_locations") as locations:
            status, payload = self.get_locations(q="", origin="https://evil.example")
        self.assertEqual(status, 403)
        self.assertEqual(payload, {"error": "request rejected"})
        locations.assert_not_called()


if __name__ == "__main__":
    unittest.main()
