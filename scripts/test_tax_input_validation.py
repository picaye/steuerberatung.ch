#!/usr/bin/env python3
"""Regression coverage for the tax API numeric-input contract.

Cards t_7c2e2d62 / t_0df3db02 / t_0abf6a33: the 2026-12-26 live probes found
fractional values (year=2026.5, rel=1.5, taxable=85000.5, fortune=100000.5),
booleans (year/rel/children/taxable/fortune = true), empty or empty-container
values (taxable="" / [] / {}, fortune="" / [], children="" / false / {},
confession="" / [] / {} / false) and negative or string-typed numerics
(taxable=-5, taxable="85000", fortune=-5, fortune="100000") all answering
HTTP 200. `int(x or default)` truncated them into a *different* filing:
taxable=true collapsed the known control from 10236 to 107 and taxable=""
produced a zero-tax result.

Every case below must return a field-specific JSON 400 and must never reach
the ESTV upstream. The accepted counterparts must keep their documented
defaults and forward the exact integers to ESTV.

No network: `_estv` is stubbed, so this runs in the Pages gate.
"""
import http.client
import json
import threading
import unittest
from unittest import mock

import lead_server

KNOWN_LOC = 430300000
CONTROL = {
    "year": 2026, "loc": KNOWN_LOC, "rel": 1, "confession": "NONE",
    "children": [], "taxable": 85000, "fortune": 100000,
}


class StubEstv:
    """Records the forwarded payload instead of calling the federal API."""

    def __init__(self):
        self.calls = []

    def __call__(self, operation, payload):
        self.calls.append((operation, payload))
        return {"response": {
            "IncomeTaxFed": 1, "IncomeTaxCanton": 2, "IncomeTaxCity": 3,
            "IncomeTaxChurch": 4, "FortuneTaxCanton": 0, "FortuneTaxCity": 0,
            "FortuneTaxChurch": 0, "PersonalTax": 0, "TotalNetTax": 10236,
            "Location": {"City": "Kaiseraugst"}}}


class TaxCalcTest(unittest.TestCase):
    """tax_calc() level: every malformed value is a field-specific 400."""

    def setUp(self):
        self.stub = StubEstv()
        self.patcher = mock.patch.object(lead_server, "_estv", self.stub)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def error_for(self, payload):
        """Return the error message for a payload that must be rejected."""
        out = lead_server.tax_calc(payload)
        self.assertFalse(out.get("ok"), "expected rejection, got %r" % (out,))
        self.assertIn("error", out)
        self.assertEqual(self.stub.calls, [], "rejected input reached ESTV")
        return out["error"]

    def test_fractional_numerics_are_rejected(self):
        # t_7c2e2d62
        self.assertEqual(
            self.error_for(dict(CONTROL, year=2026.5)),
            "year must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, rel=1.5)), "rel must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, taxable=85000.5)),
            "taxable must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, fortune=100000.5)),
            "fortune must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, children=[1.5])),
            "children age must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, children=[{"age": 1.5}])),
            "children age must be a whole number")

    def test_boolean_numerics_are_rejected(self):
        # bool is a Python int, so int(True) used to silently mean 1.
        for field in ("year", "rel", "taxable", "fortune"):
            self.assertEqual(
                self.error_for(dict(CONTROL, **{field: True})),
                "%s must be a whole number" % field, field)
        self.assertEqual(
            self.error_for(dict(CONTROL, children=[True])),
            "children age must be a whole number")
        self.assertEqual(
            self.error_for(dict(CONTROL, taxable=False)),
            "taxable must be a whole number")

    def test_empty_and_empty_container_values_are_rejected(self):
        # t_0df3db02
        for field in ("taxable", "fortune"):
            for empty in ("", [], {}):
                self.assertIn(
                    self.error_for(dict(CONTROL, **{field: empty})),
                    ("taxable must not be empty", "fortune must not be empty",
                     "invalid taxable income", "invalid fortune"), field)
        for empty in ("", False, {}):
            self.assertEqual(
                self.error_for(dict(CONTROL, children=empty)),
                "children must be a list", empty)
        for empty in ("", [], {}, False):
            self.assertEqual(
                self.error_for(dict(CONTROL, confession=empty)),
                "confession must be a non-empty string", empty)

    def test_negative_and_string_typed_numerics_are_rejected(self):
        # t_0abf6a33
        self.assertEqual(self.error_for(dict(CONTROL, taxable=-5)),
                         "taxable must not be negative")
        self.assertEqual(self.error_for(dict(CONTROL, taxable=-1000000)),
                         "taxable must not be negative")
        self.assertEqual(self.error_for(dict(CONTROL, fortune=-5)),
                         "fortune must not be negative")
        self.assertEqual(self.error_for(dict(CONTROL, taxable="85000")),
                         "taxable must be a number, not a string")
        self.assertEqual(self.error_for(dict(CONTROL, fortune="100000")),
                         "fortune must be a number, not a string")

    def test_unknown_and_non_numeric_location_still_rejected(self):
        # pre-existing contract (t_434c3692 / t_dbb536bd) must not regress
        self.assertEqual(self.error_for(dict(CONTROL, loc=999999999)),
                         "unknown location")
        self.assertEqual(self.error_for(dict(CONTROL, loc="abc")),
                         "unknown location")
        self.assertEqual(self.error_for(dict(CONTROL, loc=430300000.5)),
                         "unknown location")

    def test_non_numeric_strings_keep_their_field_errors(self):
        # the original test_lead_server.py contract, asserted here too
        self.assertEqual(self.error_for(dict(CONTROL, year="abc")),
                         "invalid year")
        self.assertEqual(self.error_for(dict(CONTROL, rel="abc")),
                         "invalid relationship")
        self.assertEqual(self.error_for(dict(CONTROL, taxable="abc")),
                         "invalid taxable income")
        self.assertEqual(self.error_for(dict(CONTROL, fortune="abc")),
                         "invalid fortune")
        self.assertEqual(self.error_for(dict(CONTROL, children=[["x"]])),
                         "invalid children")
        self.assertEqual(lead_server.tax_calc([]), {"error": "invalid request"})


class TaxCalcAcceptedTest(unittest.TestCase):
    """The valid baselines still compute, with no silent truncation."""

    def setUp(self):
        self.stub = StubEstv()
        self.patcher = mock.patch.object(lead_server, "_estv", self.stub)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_known_control_returns_ok(self):
        out = lead_server.tax_calc(dict(CONTROL))
        self.assertTrue(out.get("ok"), out)
        self.assertEqual(out["tax"]["total"], 10236)
        self.assertEqual(out["tax"]["location"], "Kaiseraugst")
        self.assertEqual(len(self.stub.calls), 1)
        _, payload = self.stub.calls[0]
        self.assertEqual(payload["TaxYear"], 2026)
        self.assertEqual(payload["TaxLocationID"], KNOWN_LOC)
        self.assertEqual(payload["Relationship"], 1)
        self.assertEqual(payload["Confession1"], "NONE")
        self.assertEqual(payload["Children"], [])
        self.assertEqual(payload["TaxableIncomeCanton"], 85000)
        self.assertEqual(payload["TaxableIncomeFed"], 85000)
        self.assertEqual(payload["TaxableFortune"], 100000)

    def test_zero_fortune_baseline_still_accepted(self):
        # t_0df3db02 baseline: taxable 85000, fortune 0, children [], NONE
        out = lead_server.tax_calc(dict(CONTROL, fortune=0))
        self.assertTrue(out.get("ok"), out)
        _, payload = self.stub.calls[-1]
        self.assertEqual(payload["TaxableFortune"], 0)
        self.assertEqual(payload["TaxableIncomeCanton"], 85000)

    def test_omitted_optional_fields_keep_their_defaults(self):
        out = lead_server.tax_calc({"loc": KNOWN_LOC})
        self.assertTrue(out.get("ok"), out)
        _, payload = self.stub.calls[-1]
        self.assertEqual(payload["TaxYear"], 2026)
        self.assertEqual(payload["Relationship"], 1)
        self.assertEqual(payload["Confession1"], "NONE")
        self.assertEqual(payload["Children"], [])
        self.assertEqual(payload["TaxableIncomeCanton"], 0)
        self.assertEqual(payload["TaxableFortune"], 0)

    def test_null_optional_fields_keep_their_defaults(self):
        out = lead_server.tax_calc({"loc": KNOWN_LOC, "year": None, "rel": None,
                                    "confession": None, "children": None,
                                    "taxable": None, "fortune": None})
        self.assertTrue(out.get("ok"), out)
        _, payload = self.stub.calls[-1]
        self.assertEqual(payload["TaxYear"], 2026)
        self.assertEqual(payload["Relationship"], 1)
        self.assertEqual(payload["Confession1"], "NONE")
        self.assertEqual(payload["Children"], [])
        self.assertEqual(payload["TaxableIncomeCanton"], 0)
        self.assertEqual(payload["TaxableFortune"], 0)

    def test_integer_valued_floats_and_child_dicts_are_accepted(self):
        # JSON has no int/float split: 85000.0 is the same filing as 85000.
        out = lead_server.tax_calc(dict(
            CONTROL, year=2026.0, rel=1.0, taxable=85000.0, fortune=100000.0,
            children=[{"age": 4}, {"age": 7}]))
        self.assertTrue(out.get("ok"), out)
        _, payload = self.stub.calls[-1]
        self.assertEqual(payload["TaxYear"], 2026)
        self.assertEqual(payload["Relationship"], 1)
        self.assertEqual(payload["TaxableIncomeCanton"], 85000)
        self.assertEqual(payload["TaxableFortune"], 100000)
        self.assertEqual(payload["Children"], [{"Age": 4}, {"Age": 7}])

    def test_confession_lookup_still_normalises_case(self):
        out = lead_server.tax_calc(dict(CONTROL, confession="reformed"))
        self.assertTrue(out.get("ok"), out)
        _, payload = self.stub.calls[-1]
        self.assertEqual(payload["Confession1"], 1)
        self.assertEqual(
            lead_server.tax_calc(dict(CONTROL, confession="nope"))["error"],
            "bad confession")


class TaxHttpTest(unittest.TestCase):
    """The handler maps those errors onto a JSON 400 (not a 502)."""

    @classmethod
    def setUpClass(cls):
        cls.stub = StubEstv()
        cls.patcher = mock.patch.object(lead_server, "_estv", new=cls.stub)
        cls.patcher.start()
        cls.server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.patcher.stop()

    def post_tax(self, payload):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=10)
        try:
            connection.request("POST", "/api/tax", body=json.dumps(payload),
                               headers={"Content-Type": "application/json"})
            response = connection.getresponse()
            return response.status, json.loads(response.read().decode())
        finally:
            connection.close()

    def test_malformed_numerics_return_json_400(self):
        cases = [
            ("taxable=true", {"taxable": True}),
            ("taxable=85000.5", {"taxable": 85000.5}),
            ("taxable=-5", {"taxable": -5}),
            ("taxable='85000'", {"taxable": "85000"}),
            ("fortune=-5", {"fortune": -5}),
            ("fortune='100000'", {"fortune": "100000"}),
            ("year=2026.5", {"year": 2026.5}),
            ("rel=1.5", {"rel": 1.5}),
            ("children=[1.5]", {"children": [1.5]}),
            ("children=''", {"children": ""}),
            ("taxable=''", {"taxable": ""}),
            ("fortune=[]", {"fortune": []}),
            ("confession=''", {"confession": ""}),
        ]
        for name, override in cases:
            payload = dict(CONTROL, **override)
            field = next(iter(override))
            status, body = self.post_tax(payload)
            self.assertEqual(status, 400, "%s -> %s %r" % (name, status, body))
            self.assertIn("error", body, name)
            self.assertNotEqual(body["error"], "upstream", name)
            self.assertIn(field, json.dumps(body),
                            "%s error should name the field: %r" % (name, body))

    def test_known_control_still_returns_200(self):
        status, body = self.post_tax(dict(CONTROL))
        self.assertEqual(status, 200, body)
        self.assertTrue(body.get("ok"), body)
        self.assertEqual(body["tax"]["total"], 10236)


if __name__ == "__main__":
    unittest.main()
