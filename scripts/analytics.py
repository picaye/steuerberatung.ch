#!/usr/bin/env python3
"""Bounded, daily-retained analytics with lossless page-view aggregates."""
import collections
import datetime
import json
import os
import re
import threading


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
AGGREGATES = os.path.join(DATA_DIR, "analytics-aggregates.jsonl")
RAW_RETENTION_DAYS = 90
LOCK = threading.Lock()
ARCHIVE_NAME = re.compile(r"analytics-(\d{4}-\d{2}-\d{2})\.jsonl")


def _read_jsonl(path):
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


def _record_date(record):
    value = str(record.get("ts") or "")
    try:
        return datetime.datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return ""


def _summarize(day, records):
    pages = {}
    sessions = collections.defaultdict(set)
    referrers = collections.Counter()
    for record in records:
        page = record.get("page") or "/"
        stats = pages.setdefault(page, {"views": 0, "sessions": 0})
        stats["views"] += 1
        if record.get("sid"):
            sessions[page].add(record["sid"])
        ref = record.get("ref") or ""
        if ref and "steuerberatung.ch" not in ref:
            host = ref.split("/")[2] if ref.count("/") >= 2 else ref
            referrers[host] += 1
    for page, session_ids in sessions.items():
        pages[page]["sessions"] = len(session_ids)
        pages[page]["session_ids"] = sorted(session_ids)
    return {"date": day, "pages": pages, "referrers": dict(referrers)}


def _append_aggregate(day, records, aggregates_path):
    existing = _read_jsonl(aggregates_path)
    if any(row.get("date") == day for row in existing):
        return
    summary = _summarize(day, records)
    with open(aggregates_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(summary, ensure_ascii=False) + "\n")


def _roll_current(today, current_path, aggregates_path):
    records = _read_jsonl(current_path)
    if not records:
        return
    grouped = collections.defaultdict(list)
    for record in records:
        grouped[_record_date(record)].append(record)
    stale_days = sorted(day for day in grouped if day != today)
    if not stale_days:
        return
    for day in stale_days:
        archive = os.path.join(
            os.path.dirname(current_path), "analytics-" + day + ".jsonl")
        with open(archive, "a", encoding="utf-8") as handle:
            for record in grouped[day]:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        _append_aggregate(day, grouped[day], aggregates_path)
    temporary = current_path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        for record in grouped.get(today, []):
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    os.replace(temporary, current_path)


def _apply_retention(today, base, retention_days, aggregates_path):
    cutoff = (datetime.date.fromisoformat(today)
              - datetime.timedelta(days=retention_days)).isoformat()
    for name in sorted(os.listdir(base)):
        match = ARCHIVE_NAME.fullmatch(name)
        if not match or match.group(1) >= cutoff:
            continue
        archive = os.path.join(base, name)
        records = _read_jsonl(archive)
        if records:
            _append_aggregate(match.group(1), records, aggregates_path)
        os.unlink(archive)


def _today(now=None):
    if now is None:
        return datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    if isinstance(now, datetime.date):
        return now.isoformat()
    return _record_date({"ts": str(now)})


def retain(base=None, now=None, retention_days=RAW_RETENTION_DAYS):
    """Roll the live file and retain 90 days of raw daily archives."""
    base = base or DATA_DIR
    today = _today(now)
    current = os.path.join(base, "analytics.jsonl")
    aggregates = os.path.join(base, "analytics-aggregates.jsonl")
    os.makedirs(base, exist_ok=True)
    with LOCK:
        _roll_current(today, current, aggregates)
        _apply_retention(today, base, retention_days, aggregates)


def append_analytics(record, base=None, retention_days=RAW_RETENTION_DAYS):
    """Append one hit, moving all previous-day hits out of the live file."""
    base = base or DATA_DIR
    today = _record_date(record) or _today()
    os.makedirs(base, exist_ok=True)
    current = os.path.join(base, "analytics.jsonl")
    aggregates = os.path.join(base, "analytics-aggregates.jsonl")
    with LOCK:
        _roll_current(today, current, aggregates)
        _apply_retention(today, base, retention_days, aggregates)
        with open(current, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
