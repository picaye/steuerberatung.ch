#!/usr/bin/env python3
"""Generate localized RSS 2.0 and Atom feeds from the published guide stream.

Each locale uses the same Article metadata as its homepage latest strip,
intersected with its own sitemap. Draft and pending queue records are excluded
by the existing publishing guards rather than by a second content pipeline.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path

import gen_latest

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://steuerberatung.ch"
PUBLISHER = "Steuerberatung.ch"
LANGS = ("de", "en", "fr", "it")
LOCALES = {
    "de": {
        "prefix": "", "language": "de-CH",
        "title": "Steuerberatung.ch — Ratgeber",
        "description": "Unabhängige Steuer-Ratgeber für die Schweiz auf Deutsch.",
    },
    "en": {
        "prefix": "en/", "language": "en",
        "title": "Steuerberatung.ch — Guides",
        "description": "Independent Swiss tax guides in English.",
    },
    "fr": {
        "prefix": "fr/", "language": "fr",
        "title": "Steuerberatung.ch — Guides",
        "description": "Guides fiscaux suisses indépendants en français.",
    },
    "it": {
        "prefix": "it/", "language": "it",
        "title": "Steuerberatung.ch — Guide",
        "description": "Guide fiscali svizzeri indipendenti in italiano.",
    },
}


def hub(lang: str) -> str:
    return SITE + "/" + LOCALES[lang]["prefix"]


def sitemap_locations(lang: str) -> set[str]:
    tree = ET.parse(ROOT / f"sitemap-{lang}.xml")
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    return {
        element.findtext(namespace + "loc", "").strip()
        for element in tree.getroot().iter(namespace + "url")
    }


def current_guides(lang: str, limit: int = 3) -> list[dict]:
    locations = sitemap_locations(lang)
    selected = []
    for article in gen_latest.collect(lang):
        url = hub(lang) + article["slug"]
        if url in locations:
            selected.append({**article, "url": url})
            if len(selected) == limit:
                break
    if len(selected) != limit:
        raise RuntimeError(
            f"Expected {limit} published {lang} sitemap guides, found {len(selected)}"
        )
    return selected


def publication_date(article: dict) -> dt.date:
    return dt.date.fromisoformat(article["date"][:10])


def rss_feed(articles: list[dict], lang: str) -> str:
    locale = LOCALES[lang]
    newest = max(publication_date(article) for article in articles)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "<channel>",
        f"<title>{locale['title']}</title>",
        f"<link>{hub(lang)}</link>",
        f"<description>{locale['description']}</description>",
        f"<language>{locale['language']}</language>",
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


def escape(value: str) -> str:
    return (
        value.replace("&", "&amp;").replace("<", "&lt;")
        .replace(">", "&gt;").replace('"', "&quot;")
    )


def atom_feed(articles: list[dict], lang: str) -> str:
    locale = LOCALES[lang]
    newest = max(publication_date(article) for article in articles)
    updated = dt.datetime.combine(
        newest, dt.time(), dt.timezone.utc
    ).isoformat().replace("+00:00", "Z")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{locale["language"]}">',
        f"<title>{locale['title']}</title>",
        f'<link href="{hub(lang)}" rel="alternate"/>',
        f'<link href="{hub(lang)}atom.xml" rel="self" type="application/atom+xml"/>',
        f"<id>{hub(lang)}</id>",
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
        help="directory for locale feed files (default: repository root)",
    )
    args = parser.parse_args(argv)
    output_dir = Path(args.output_dir)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        for lang in LANGS:
            articles = current_guides(lang)
            target = output_dir / LOCALES[lang]["prefix"]
            target.mkdir(parents=True, exist_ok=True)
            (target / "feeds.xml").write_text(rss_feed(articles, lang), encoding="utf-8")
            (target / "atom.xml").write_text(atom_feed(articles, lang), encoding="utf-8")
    except (OSError, RuntimeError, ET.ParseError) as exc:
        print(f"gen_feeds: {exc}", file=sys.stderr)
        return 2
    print(f"gen_feeds: wrote 3 RSS + Atom guides for each of {len(LANGS)} locales to {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
