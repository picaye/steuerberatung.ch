#!/usr/bin/env python3
"""Regression tests for bounded analytics retention (t_bfaa43f7)."""
import datetime
import json
import os
import tempfile
import threading
import unittest
import urllib.request
from unittest import mock

import analytics
import lead_server
import metrics


def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


class AnalyticsRetentionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_new_day_rolls_previous_days_into_aggregates(self):
        current = os.path.join(self.base, "analytics.jsonl")
        write_jsonl(current, [
            {"ts": "2026-12-28T10:00:00+00:00", "page": "/old", "ref": "", "sid": "s1"},
            {"ts": "2026-12-29T10:00:00+00:00", "page": "/new", "ref": "", "sid": "s2"},
        ])

        analytics.append_analytics(
            {"ts": "2026-12-30T00:00:00+00:00", "page": "/today", "ref": "", "sid": "s3"},
            base=self.base,
        )

        self.assertEqual(read_jsonl(current), [{
            "ts": "2026-12-30T00:00:00+00:00", "page": "/today", "ref": "", "sid": "s3",
        }])
        self.assertEqual(len(read_jsonl(os.path.join(
            self.base, "analytics-2026-12-28.jsonl"))), 1)
        self.assertEqual(len(read_jsonl(os.path.join(
            self.base, "analytics-2026-12-29.jsonl"))), 1)
        aggregates = read_jsonl(os.path.join(self.base, "analytics-aggregates.jsonl"))
        self.assertEqual([row["date"] for row in aggregates], [
            "2026-12-28", "2026-12-29",
        ])
        self.assertEqual(aggregates[0]["pages"]["/old"]["views"], 1)
        self.assertEqual(aggregates[1]["pages"]["/new"]["sessions"], 1)

    def test_sessions_stay_unique_across_day_boundaries(self):
        current = os.path.join(self.base, "analytics.jsonl")
        write_jsonl(current, [
            {"ts": "2026-12-28T10:00:00+00:00", "page": "/same", "ref": "", "sid": "shared"},
            {"ts": "2026-12-29T10:00:00+00:00", "page": "/same", "ref": "", "sid": "shared"},
        ])
        analytics.append_analytics(
            {"ts": "2026-12-30T00:00:00+00:00", "page": "/same",
             "ref": "", "sid": "shared"}, base=self.base)

        report = metrics.build_report(base=self.base)

        self.assertEqual(report["total_views"], 3)
        self.assertEqual(report["pages"]["/same"], {"views": 3, "sessions": 1})

    def test_metrics_continue_after_rollover(self):
        current = os.path.join(self.base, "analytics.jsonl")
        write_jsonl(current, [
            {"ts": "2026-12-28T10:00:00+00:00", "page": "/old",
             "ref": "https://example.com/story", "sid": "shared"},
            {"ts": "2026-12-29T10:00:00+00:00", "page": "/new",
             "ref": "", "sid": "shared"},
        ])
        analytics.append_analytics(
            {"ts": "2026-12-30T00:00:00+00:00", "page": "/today",
             "ref": "", "sid": "shared"}, base=self.base)
        analytics.append_analytics(
            {"ts": "2026-12-30T00:01:00+00:00", "page": "/today",
             "ref": "", "sid": "other"}, base=self.base)

        report = metrics.build_report(base=self.base)

        self.assertEqual(report["total_views"], 4)
        self.assertEqual(report["pages"]["/old"], {"views": 1, "sessions": 1})
        self.assertEqual(report["pages"]["/new"], {"views": 1, "sessions": 1})
        self.assertEqual(report["pages"]["/today"], {"views": 2, "sessions": 2})
        self.assertEqual(report["top_referrers"], [("example.com", 1)])

    def test_track_handler_rolls_history_before_appending(self):
        current = os.path.join(self.base, "analytics.jsonl")
        write_jsonl(current, [{
            "ts": "2020-01-01T00:00:00+00:00", "page": "/old", "ref": "", "sid": "old",
        }])
        server = lead_server.HTTPServer(("127.0.0.1", 0), lead_server.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with mock.patch.object(lead_server, "ANALYTICS", current):
                lead_server.reset_rate_limits()
                with urllib.request.urlopen("http://127.0.0.1:%d/track?p=/handler"
                                            % server.server_port) as response:
                    self.assertEqual(response.status, 204)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

        records = read_jsonl(current)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["page"], "/handler")
        aggregates = read_jsonl(os.path.join(self.base, "analytics-aggregates.jsonl"))
        self.assertEqual(len(aggregates), 1)
        self.assertEqual(aggregates[0]["pages"]["/old"]["views"], 1)

    def test_metrics_tolerate_malformed_jsonl(self):
        current = os.path.join(self.base, "analytics.jsonl")
        write_jsonl(current, [{
            "ts": "2026-12-28T10:00:00+00:00", "page": "/ok", "ref": "", "sid": "s",
        }])
        with open(current, "a", encoding="utf-8") as handle:
            handle.write("{not json}\n")
        with open(os.path.join(self.base, "analytics-aggregates.jsonl"),
                  "w", encoding="utf-8") as handle:
            handle.write("{not json}\n")
        with open(os.path.join(self.base, "leads.jsonl"),
                  "w", encoding="utf-8") as handle:
            handle.write("{not json}\n")

        report = metrics.build_report(base=self.base)

        self.assertEqual(report["total_views"], 1)
        self.assertEqual(report["pages"]["/ok"]["views"], 1)
        self.assertEqual(report["total_leads"], 0)

    def test_retention_keeps_90_days_and_archives_older_days(self):
        today = datetime.date(2026, 12, 29)
        cutoff = today - datetime.timedelta(days=90)
        old = (cutoff - datetime.timedelta(days=1)).isoformat()
        current_day = today.isoformat()
        current = os.path.join(self.base, "analytics.jsonl")
        old_archive = os.path.join(self.base, "analytics-" + old + ".jsonl")
        write_jsonl(current, [{
            "ts": current_day + "T00:00:00+00:00", "page": "/today", "ref": "", "sid": "s",
        }])
        write_jsonl(old_archive, [{
            "ts": old + "T00:00:00+00:00", "page": "/old", "ref": "", "sid": "old",
        }])
        write_jsonl(os.path.join(self.base, "analytics-aggregates.jsonl"), [{
            "date": old,
            "pages": {"/old": {"views": 1, "sessions": 1}},
            "referrers": {},
        }])

        analytics.retain(base=self.base, now=current_day + "T00:00:00+00:00")

        self.assertFalse(os.path.exists(old_archive))
        aggregates = read_jsonl(os.path.join(self.base, "analytics-aggregates.jsonl"))
        self.assertEqual([row["date"] for row in aggregates], [old])
        self.assertEqual(read_jsonl(current)[0]["page"], "/today")


if __name__ == "__main__":
    unittest.main()
