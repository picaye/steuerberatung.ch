#!/usr/bin/env python3
"""End-to-end health probe for the steuerberatung.ch tax pipeline.

The public /health endpoint only proves that lead_server is listening. This
probe also exercises the official-tax proxy and location autocomplete so an
upstream ESTV failure cannot hide behind a green health check (t_a2d35b9d).
"""

import json
import urllib.error
import urllib.request

BASE = "https://lead.steuerberatung.ch"
HEALTH_URL = BASE + "/health"
TAX_URL = BASE + "/api/tax"
LOCATIONS_URL = BASE + "/api/tax/locations?q=Kaiseraugst"
TAX_PAYLOAD = {
    "year": 2026,
    "loc": "430300000",
    "rel": 1,
    "confession": "NONE",
    "children": [],
    "taxable": 85000,
    "fortune": 100000,
}


def fetch_json(url, payload=None):
    """Return (HTTP status, decoded JSON body), including HTTP error bodies."""
    data = None
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (compatible)",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        url, data=data, headers=headers, method="POST" if data else "GET"
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        raw = exc.read().decode("utf-8", errors="replace")
    except Exception as exc:
        return 0, {"error": type(exc).__name__, "detail": str(exc)[:160]}
    try:
        body = json.loads(raw)
    except json.JSONDecodeError:
        body = {"error": "invalid_json", "detail": raw[:160]}
    return status, body


def evaluate(health, tax, locations):
    errors = []
    if health[0] != 200 or not health[1].get("ok"):
        errors.append("health %s %s" % (health[0], health[1]))
    if tax[0] != 200:
        errors.append("tax %s %s" % (tax[0], tax[1]))
    if locations[0] != 200:
        errors.append("locations %s %s" % (locations[0], locations[1]))
    return errors


def main():
    health = fetch_json(HEALTH_URL)
    tax = fetch_json(TAX_URL, TAX_PAYLOAD)
    locations = fetch_json(LOCATIONS_URL)
    print("health %s %s" % (health[0], json.dumps(health[1], sort_keys=True)))
    print("tax %s %s" % (tax[0], json.dumps(tax[1], sort_keys=True)))
    print("locations %s %s" % (locations[0], json.dumps(locations[1], sort_keys=True)))
    errors = evaluate(health, tax, locations)
    if errors:
        print("ALERT @cto: end-to-end tax pipeline failed; see the responses above")
        return 1
    print("PIPELINE OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
