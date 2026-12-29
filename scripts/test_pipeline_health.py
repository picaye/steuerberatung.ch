import contextlib
import io
import unittest
from unittest import mock

import check_pipeline_health as probe


class PipelineHealthTest(unittest.TestCase):
    def test_health_green_with_tax_failure_is_alerted(self):
        errors = probe.evaluate(
            (200, {"ok": True, "version": 4}),
            (502, {"error": "upstream", "detail": "HTTP Error 403: Forbidden"}),
            (200, {"ok": True, "locations": []}),
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("tax 502", errors[0])
        self.assertIn("HTTP Error 403: Forbidden", errors[0])

    def test_health_green_with_locations_failure_is_alerted(self):
        errors = probe.evaluate(
            (200, {"ok": True}),
            (200, {"ok": True}),
            (502, {"error": "upstream", "detail": "HTTP Error 403: Forbidden"}),
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("locations 502", errors[0])

    def test_main_quotes_all_endpoints_and_escalates(self):
        responses = [
            (200, {"ok": True, "version": 4}),
            (502, {"error": "upstream", "detail": "HTTP Error 403: Forbidden"}),
            (200, {"ok": True, "locations": []}),
        ]
        output = io.StringIO()
        with mock.patch.object(probe, "fetch_json", side_effect=responses):
            with contextlib.redirect_stdout(output):
                code = probe.main()
        self.assertEqual(code, 1)
        text = output.getvalue()
        self.assertIn("health 200", text)
        self.assertIn("tax 502", text)
        self.assertIn("locations 200", text)
        self.assertIn("HTTP Error 403: Forbidden", text)
        self.assertIn("ALERT @cto", text)


if __name__ == "__main__":
    unittest.main()
