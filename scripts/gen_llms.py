#!/usr/bin/env python3
"""Generate /llms.txt from published Article and canton WebPage pages."""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = (("de", ""), ("en", "en/"), ("fr", "fr/"), ("it", "it/"))
LANG_CODES = tuple(lang for lang, _ in LANGS)
EXPECTED_ARTICLES = 204
EXPECTED_KANTON = 104


def html_files():
    files = sorted(ROOT.glob("*.html"))
    for lang in ("en", "fr", "it"):
        files.extend(sorted((ROOT / lang).glob("*.html")))
        kanton = ROOT / lang / "kanton"
        if kanton.is_dir():
            files.extend(sorted(kanton.glob("*.html")))
    kanton = ROOT / "kanton"
    if kanton.is_dir():
        files.extend(sorted(kanton.glob("*.html")))
    return [p for p in files if not p.name.startswith("yandex_")]


def lang_for(path: Path) -> str:
    parts = path.relative_to(ROOT).parts
    return parts[0] if parts[0] in LANG_CODES else "de"


def records():
    found = []
    article_count = 0
    kanton_count = 0
    for path in html_files():
        is_kanton = "kanton" in path.relative_to(ROOT).parts
        text = path.read_text(encoding="utf-8")
        head = text[:2000]
        if 'name="robots"' in head and "noindex" in head:
            continue
        has_article = '"@type": "Article"' in text or '"@type":"Article"' in text
        if not is_kanton and not has_article:
            continue
        if is_kanton and '"@type": "WebPage"' not in text and '"@type":"WebPage"' not in text:
            continue
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', text)
        heading = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
        if not canonical or not heading:
            raise RuntimeError(f"Published catalogue page without canonical/h1: {path}")
        title = html.unescape(re.sub(r"<[^>]+>", "", heading.group(1))).strip()
        title = re.sub(r"\s+", " ", title)
        found.append((lang_for(path), title, canonical.group(1)))
        if is_kanton:
            kanton_count += 1
        else:
            article_count += 1
    if article_count != EXPECTED_ARTICLES:
        raise RuntimeError(f"Expected {EXPECTED_ARTICLES} Article pages, found {article_count}")
    if kanton_count != EXPECTED_KANTON:
        raise RuntimeError(f"Expected {EXPECTED_KANTON} canton WebPage guides, found {kanton_count}")
    return found


def render(rows):
    lines = [
        "# Steuerberatung.ch published guides",
        "",
        "Multilingual Swiss tax guides published on steuerberatung.ch.",
        "This catalogue is generated from published Article and canton WebPage pages and their canonical URLs.",
        "",
    ]
    for lang, _prefix in LANGS:
        selected = [row for row in rows if row[0] == lang]
        lines.append(f"## {lang.upper()} ({len(selected)} guides)")
        lines.append("")
        for _, title, url in selected:
            safe_title = re.sub(r"([\\[\]])", r"\\\1", title)
            lines.append(f"- [{safe_title}]({url})")
        lines.append("")
    lines.append("## Tools")
    lines.append("")
    lines.append("Interactive calculators (lead capture), available in all four locales:")
    lines.append("- [3a-rechner](https://steuerberatung.ch/3a-rechner.html)")
    lines.append("- [Bezugsrechner](https://steuerberatung.ch/bezugsrechner.html)")
    lines.append("- [Steuerrechner](https://steuerberatung.ch/rechner.html)")
    lines.append("")
    lines.append("Feeds:")
    lines.append("- [RSS](https://steuerberatung.ch/feeds.xml)")
    lines.append("- [Atom](https://steuerberatung.ch/atom.xml)")
    lines.append("")
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--output",
        default=ROOT / "llms.txt",
        help="write the generated catalogue here (default: repository llms.txt)",
    )
    args = parser.parse_args(argv)
    rows = records()
    output = render(rows)
    destination = Path(args.output)
    try:
        if destination.is_absolute():
            destination.write_text(output, encoding="utf-8")
        else:
            (ROOT / args.output).write_text(output, encoding="utf-8")
    except OSError as exc:
        print(f"llms.txt: cannot write {destination}: {exc}", file=sys.stderr)
        return 2
    print(f"llms.txt: {len(rows)} guide links, four locales -> {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
