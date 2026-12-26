#!/usr/bin/env python3
"""Tax API user-agent regression for t_c5754e06.

The public contract is:
  * Mozilla UA: HTTP 200 and a valid, non-empty locations payload.
  * default urllib UA: HTTP 200, or HTTP 403 as the documented Cloudflare
    edge block (the origin itself serves 200; see t_91f7b3de).
Any other status is a regression. The hermetic cases prove that a Mozilla
failure and an unexpected urllib failure are both rejected.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
import unittest
from unittest.mock import patch

URL = "https://lead.steuerberatung.ch/api/tax/locations?q=Kaiseraugst"
MOZILLA_UA = "Mozilla/5.0 (compatible; tax-regression-test/1.0)"


class FakeResponse:
    def __init__(self, status: int, body: bytes) -> None:
        self.status = status
        self.body = body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args) -> bool:
        return False

    def read(self) -> bytes:
        return self.body


def fetch(url: str, user_agent: str | None) -> tuple[int, object | None]:
    headers = {} if user_agent is None else {"User-Agent": user_agent}
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            raw = response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, None

    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"non-JSON response for {user_agent}: {exc}") from exc
    return status, payload


def assert_locations(status: int, payload: object | None, ua: str) -> None:
    if status != 200:
        raise AssertionError(f"{ua}: expected HTTP 200, got {status}")
    if not isinstance(payload, dict) or payload.get("ok") is not True:
        raise AssertionError(f"{ua}: response is not ok: {payload!r}")
    locations = payload.get("locations")
    if not isinstance(locations, list) or not locations:
        raise AssertionError(f"{ua}: locations payload is empty: {payload!r}")


def check_contract(url: str = URL) -> dict[str, object]:
    mozilla_status, mozilla_payload = fetch(url, MOZILLA_UA)
    assert_locations(mozilla_status, mozilla_payload, "Mozilla UA")

    urllib_status, urllib_payload = fetch(url, None)
    if urllib_status == 403:
        urllib_result = "documented Cloudflare edge block"
    elif urllib_status == 200:
        assert_locations(urllib_status, urllib_payload, "urllib UA")
        urllib_result = "200"
    else:
        raise AssertionError(
            f"urllib UA: expected 200 or documented 403, got {urllib_status}"
        )

    return {
        "mozilla": mozilla_status,
        "urllib": urllib_status,
        "urllib_result": urllib_result,
    }


class TaxApiUserAgentTest(unittest.TestCase):
    def test_live_user_agent_contract(self) -> None:
        result = check_contract()
        print(f"tax API UA contract: {result}")
        self.assertEqual(result["mozilla"], 200)
        self.assertIn(result["urllib"], (200, 403))

    def test_mozilla_regression_is_rejected(self) -> None:
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse(503, b'{"ok": false}'),
        ):
            with self.assertRaises(AssertionError):
                check_contract()

    def test_unexpected_urllib_status_is_rejected(self) -> None:
        good = FakeResponse(
            200,
            json.dumps(
                {"ok": True, "locations": [{"id": 430300000, "city": "Kaiseraugst"}]}
            ).encode(),
        )

        def by_agent(
            request: urllib.request.Request, timeout: float | None = None
        ) -> FakeResponse:
            if request.get_header("User-agent") == MOZILLA_UA:
                return good
            return FakeResponse(500, b'{"ok": false}')

        with patch("urllib.request.urlopen", side_effect=by_agent):
            with self.assertRaises(AssertionError):
                check_contract()


if __name__ == "__main__":
    unittest.main()
