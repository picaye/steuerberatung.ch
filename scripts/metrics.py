#!/usr/bin/env python3
"""Site metrics: per-page views, sessions, referrers and conversions.

Reads the bounded raw analytics file, 90 days of raw daily archives, compact
lifetime aggregates, and leads/orders. The CLI report is unchanged; tests call
build_report() against an isolated data directory.
"""
import collections
import datetime
import json
import os
import sys

import analytics

BASE = analytics.DATA_DIR
ARCHIVE_NAME = analytics.ARCHIVE_NAME


def load(name, base=BASE):
    path = os.path.join(base, name)
    if not os.path.exists(path):
        return []
    records = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except (ValueError, TypeError):
                continue
    return records


def raw_records(base=BASE):
    """Return raw records not already represented in the aggregate history."""
    aggregates = load("analytics-aggregates.jsonl", base)
    covered = {row.get("date") for row in aggregates if row.get("date")}
    paths = [os.path.join(base, "analytics.jsonl")]
    paths += [os.path.join(base, name) for name in sorted(os.listdir(base))
              if ARCHIVE_NAME.fullmatch(name)]
    for path in paths:
        match = ARCHIVE_NAME.fullmatch(os.path.basename(path))
        if match and match.group(1) in covered:
            continue
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    try:
                        yield json.loads(line)
                    except (ValueError, TypeError):
                        continue


def build_report(base=BASE):
    pages = collections.Counter()
    sessions = collections.defaultdict(set)
    refs = collections.Counter()
    total_views = 0

    for aggregate in load("analytics-aggregates.jsonl", base):
        for page, stats in aggregate.get("pages", {}).items():
            views = stats.get("views", 0)
            pages[page] += views
            sessions[page].update(stats.get("session_ids", []))
            total_views += views
        for host, count in aggregate.get("referrers", {}).items():
            refs[host] += count

    for record in raw_records(base):
        page = record.get("page") or "/"
        pages[page] += 1
        total_views += 1
        if record.get("sid"):
            sessions[page].add(record["sid"])
        ref = record.get("ref") or ""
        if ref and "steuerberatung.ch" not in ref:
            host = ref.split("/")[2] if ref.count("/") >= 2 else ref
            refs[host] += 1

    leads = load("leads.jsonl", base)
    orders = load("orders.jsonl", base)
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_views": total_views,
        "total_leads": len(leads),
        "total_orders": len(orders),
        "pages": {
            page: {"views": pages[page], "sessions": len(sessions[page])}
            for page in pages
        },
        "top_referrers": refs.most_common(10),
    }


if __name__ == "__main__":
    report = build_report()
    if "--json" in sys.argv:
        print(json.dumps(report, ensure_ascii=False))
    else:
        print(f"Views: {report['total_views']} | Leads: {report['total_leads']} | Orders: {report['total_orders']}")
        print("Top pages:")
        top_pages = sorted(report["pages"].items(),
                           key=lambda item: item[1]["views"], reverse=True)[:12]
        for page, count in top_pages:
            print(f"  {page}: {count['views']} views, {count['sessions']} sessions")
        if report["top_referrers"]:
            print("Top referrers: " + ", ".join(
                f"{host}({count})" for host, count in report["top_referrers"][:5]))
