#!/usr/bin/env python3
"""Generate RSS 2.0 and Atom feeds from the published German guide stream.

The source is deliberately the same Article metadata used by the homepage
"latest" strips (scripts/gen_latest.py), intersected with sitemap-de.xml.  Draft
and pending queue records are therefore excluded by the existing publishing
guards rather than by a second, divergent content pipeline.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape

import gen_latest

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://steuerberatung.ch"
PUBLISHER = "Steuerberatung.ch"
RSS_PATH = ROOT / "feeds.xml"
ATOM_PATH = ROOT / "atom.xml"


def sitemap_locations() -> set[str]:
    tree = ET.parse(ROOT / "sitemap-de.xml")
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    return {
        element.findtext(namespace + "loc", "").strip()
        for element in tree.getroot().iter(namespace + "url")
    }


def current_guides(limit: int = 3) -> list[dict]:
    locations = sitemap_locations()
    selected = []
    for article in gen_latest.collect("de"):
        url = SITE + "/" + article["slug"]
        if url in locations:
            selected.append({**article, "url": url})
            if len(selected) == limit:
                break
    if len(selected) != limit:
        raise RuntimeError(f"Expected {limit} published sitemap guides, found {len(selected)}")
    return selected


def publication_date(article: dict) -> dt.date:
    return dt.date.fromisoformat(article["date"][:10])


def rss_feed(articles: list[dict]) -> str:
    newest = max(publication_date(article) for article in articles)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "<channel>",
        "<title>Steuerberatung.ch — Ratgeber</title>",
        f"<link>{SITE}/</link>",
        "<description>Unabhängige Steuer-Ratgeber für die Schweiz auf Deutsch.</description>",
        "<language>de-CH</language>",
        f"<lastBuildDate>{format_datetime(dt.datetime.combine(newest, dt.time(), dt.timezone.utc))}</lastBuildDate>",
    ]
    for article in articles:
        published = dt.datetime.combine(
            publication_date(article), dt.time(), dt.timezone.utc
        )
        lines.extend([
            "<item>",
            f"<title>{escape(article['headline'])}</title>",
            f"<link>{escape(article['url'])}</link>",
            f"<guid isPermaLink=\"true\">{escape(article['url'])}</guid>",
            f"<pubDate>{format_datetime(published)}</pubDate>",
            f"<description>{escape(article['desc'])}</description>",
            "</item>",
        ])
    lines.extend(["</channel>", "</rss>", ""])
    return "\n".join(lines)


def atom_feed(articles: list[dict]) -> str:
    newest = max(publication_date(article) for article in articles)
    updated = dt.datetime.combine(
        newest, dt.time(), dt.timezone.utc
    ).isoformat().replace("+00:00", "Z")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="de-CH">',
        "<title>Steuerberatung.ch — Ratgeber</title>",
        f'<link href="{SITE}/" rel="alternate"/>',
        f'<link href="{SITE}/atom.xml" rel="self" type="application/atom+xml"/>',
        f"<id>{SITE}/</id>",
        f"<updated>{updated}</updated>",
        f"<author><name>{PUBLISHER}</name></author>",
    ]
    for article in articles:
        published = dt.datetime.combine(
            publication_date(article), dt.time(), dt.timezone.utc
        )
        lines.extend([
            "<entry>",
            f"<title>{escape(article['headline'])}</title>",
            f'<link href="{escape(article["url"])}"/>',
            f'<id>{escape(article["url"])}</id>',
            f'<published>{published.isoformat().replace("+00:00", "Z")}</published>',
            f'<updated>{published.isoformat().replace("+00:00", "Z")}</updated>',
            f"<author><name>{PUBLISHER}</name></author>",
            f'<summary>{escape(article["desc"])}</summary>',
            "</entry>",
        ])
    lines.extend(["</feed>", ""])
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--output-dir",
        default=str(ROOT),
        help="directory for feeds.xml and atom.xml (default: repository root)",
    )
    args = parser.parse_args(argv)
    output_dir = Path(args.output_dir)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        articles = current_guides()
        (output_dir / "feeds.xml").write_text(rss_feed(articles), encoding="utf-8")
        (output_dir / "atom.xml").write_text(atom_feed(articles), encoding="utf-8")
    except (OSError, RuntimeError, ET.ParseError) as exc:
        print(f"gen_feeds: {exc}", file=sys.stderr)
        return 2
    print(f"gen_feeds: wrote {len(articles)} RSS + Atom guides to {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
