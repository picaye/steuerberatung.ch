#!/usr/bin/env python3
"""Whole-site validator for steuerberatung.ch (4-language static site).

Run from anywhere:  python3 <repo>/scripts/validate_site.py
Exit 0 = all checks pass; exit 1 with a report otherwise.

Checks per page (root DE + en/ fr/ it/):
  1. html lang attribute matches directory (de/en/fr-CH/it-CH)
  2. exactly 4 lang-switcher anchors; the current language one active+aria-current
  3. exactly 5 hreflang alternates (de-CH/en/fr-CH/it-CH/x-default)
  4. canonical present and pointing at this language's URL
  5. assets referenced with the right prefix (../assets/ in lang dirs, assets/ at root)
  6. every internal href resolves to an existing file
  7. no cross-language leakage: lang-dir pages must not link ../<page>.html
     when <page>.html exists in their own dir
  8. RELATED block (where present): exactly 3 internal links, no self-link,
     all resolving inside the page's own language dir, no cross-language hrefs
"""
import re, glob, os, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT_LANG = {'': 'de', 'kanton': 'de', 'en': 'en', 'fr': 'fr-CH', 'it': 'it-CH'}
EXPECT_ACTIVE = {'kanton': 'DE', '': 'DE', 'en': 'EN', 'fr': 'FR', 'it': 'IT'}
BASE = 'https://steuerberatung.ch'

os.chdir(REPO)
files = sorted(glob.glob('*.html')) + sorted(glob.glob('kanton/*.html'))
for lang in ('en', 'fr', 'it'):
    files += sorted(glob.glob(f'{lang}/*.html'))
    files += sorted(glob.glob(f'{lang}/kanton/*.html'))

files = [f for f in files if 'yandex_' not in f]
problems = []
for f in files:
    d = os.path.dirname(f)  # '' | en | fr | it
    s = open(f).read()
    page = os.path.basename(f)
    rel_url = f'{BASE}/{f}' if d else f'{BASE}/{page}'
    if page == 'index.html':
        rel_url = f'{BASE}/{d + "/" if d else ""}'

    m = re.search(r'<html lang="([^"]+)"', s)
    if not m or m.group(1) != EXPECT_LANG[d.split('/')[0]]:
        problems.append(f'{f}: html lang={m.group(1) if m else None} want={EXPECT_LANG[d.split('/')[0]]}')

    # noindex stub pages (e.g. rechner.html takedown) carry no switcher/hreflang
    if 'content="noindex' in s:
        continue

    navs = re.findall(r'class="lang[ "]', s)
    if len(navs) != 4:
        problems.append(f'{f}: lang switcher anchors={len(navs)} want=4')
    act = re.search(r'class="lang active"[^>]*>([A-Z]{2})<', s)
    if not act or act.group(1) != EXPECT_ACTIVE[d.split('/')[0]]:
        problems.append(f'{f}: active switcher={act.group(1) if act else None} want={EXPECT_ACTIVE[d.split('/')[0]]}')

    hl = s.count('hreflang=')
    if hl != 5:
        problems.append(f'{f}: hreflang count={hl} want=5')

    canon = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not canon:
        problems.append(f'{f}: missing canonical')
    elif canon.group(1) != rel_url:
        problems.append(f'{f}: canonical={canon.group(1)} want={rel_url}')

    if d:
        if 'href="../assets/' not in s and '../assets/' not in s:
            problems.append(f'{f}: assets not rebased to ../assets/')
        # cross-language leakage: ../<page>.html where <page>.html exists in own dir
        for href in set(re.findall(r'href="\.\./([a-z0-9-]+\.html)"', s)):
            if href != 'index.html' and os.path.exists(f'{d}/{href}'):
                problems.append(f'{f}: leaks to ../{href} (exists as {d}/{href})')
    else:
        if '../assets/' in s:
            problems.append(f'{f}: root page must not use ../assets/')

# link resolution across the whole site
for f in files:
    d = os.path.dirname(f)
    for href in re.findall(r'href="([^"]+)"', open(f).read()):
        if href.startswith(('http', 'mailto:', '#', 'tel:')):
            continue
        path = href.split('#')[0].split('?')[0]
        if not path:
            continue
        if path.startswith('/'):
            # site-absolute URL -> resolve against repo root
            t = os.path.normpath(os.path.join('.', path.lstrip('/')))
        else:
            t = os.path.normpath(os.path.join(d, path))
        if not os.path.exists(t):
            problems.append(f'{f}: broken link -> {href}')

# 8. RELATED block well-formedness (t_b74df8d0, CTO 2026-10-16):
#    multilingual related blocks are the site rule — every page that carries
#    a RELATED block must have exactly 3 internal links, no self-link, all
#    resolving inside its own language dir, and no cross-language hrefs.
rel_pages = 0
for f in files:
    s = open(f, encoding='utf-8').read()
    if 'RELATED:START' not in s:
        continue
    rel_pages += 1
    d = os.path.dirname(f)
    page = os.path.basename(f)
    m = re.search(r'RELATED:START(.*?)RELATED:END', s, re.S)
    if not m:
        problems.append(f'{f}: RELATED:START without matching RELATED:END')
        continue
    hrefs = re.findall(r'href="([^"]+)"', m.group(1))
    if len(hrefs) != 3:
        problems.append(f'{f}: RELATED links={len(hrefs)} want=3')
    for href in hrefs:
        if href.startswith(('http', 'mailto:', 'tel:', '#')):
            problems.append(f'{f}: RELATED link not internal: {href}')
            continue
        path = href.split('#')[0].split('?')[0]
        if not path or path.startswith('/') or path.startswith('../') \
                or re.match(r'(en|fr|it)/', path):
            problems.append(f'{f}: RELATED cross-language/absolute href: {href}')
            continue
        if path == page:
            problems.append(f'{f}: RELATED self-link: {href}')
        if not os.path.exists(os.path.normpath(os.path.join(d, path))):
            problems.append(f'{f}: RELATED broken link -> {href}')
print(f'RELATED gate: {rel_pages} pages with block checked')

# 8. inline JS must parse (node --check) — catches string/regex bugs before push
#    (t_47f77cb2: broken 3a-rechner JS passed CI 3x because nothing ever
#    parsed the inline <script> blocks shipped inside HTML pages.)
#    Match <script> with optional attributes but skip non-JS types (ld+json).
import subprocess, tempfile
inline_checked = 0
inline_files = []
for f in files:
    s = open(f, encoding='utf-8').read()
    hit = 0
    for i, m in enumerate(re.finditer(r'<script((?![^>]*type="application/ld\+json")[^>]*)>(.*?)</script>', s, re.S)):
        attrs, js = m.group(1), m.group(2)
        if 'src=' in attrs:
            continue  # external script — not inline
        if len(js.strip()) < 10:
            continue  # skip empty/placeholder blocks
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as tf:
            tf.write(js); tmp = tf.name
        r = subprocess.run(['node', '--check', tmp], capture_output=True, text=True)
        inline_checked += 1; hit += 1
        if r.returncode != 0:
            # node's stderr ends with a version banner; surface the SyntaxError line
            err = next((ln for ln in r.stderr.splitlines() if 'Error' in ln),
                       r.stderr.strip().splitlines()[-1] if r.stderr.strip() else '?')
            problems.append(f'{f}: inline script #{i} syntax error: {err.strip()}')
        os.unlink(tmp)
    if hit:
        inline_files.append(f'{f} ({hit})')
print(f'inline JS gate: {inline_checked} inline scripts parsed with node --check')
print('inline JS gate files: ' + ', '.join(inline_files))

# 9. Sitemap freshness gate (t_6bd04582 / t_bdcb6a83): sitemap lastmod is set
#    at generation time by mksitemap.py (date.today()). Fail when the newest
#    <lastmod> date is older than the HEAD commit date (UTC) — a frozen
#    lastmod hides missed deploys. Compare HEAD commit date (git log) vs
#    max <lastmod> in sitemap.xml (index + per-language files).
try:
    _r = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%ct'],
                        capture_output=True, text=True, timeout=10)
    if _r.returncode == 0 and _r.stdout.strip().isdigit():
        head_ts = int(_r.stdout.strip())
        _lmods = []
        for _p in ['sitemap.xml', 'sitemap-de.xml', 'sitemap-en.xml',
                   'sitemap-fr.xml', 'sitemap-it.xml', 'sitemap-kanton.xml']:
            if os.path.exists(os.path.join(REPO, _p)):
                _lmods += re.findall(r'<lastmod>([^<]+)</lastmod>',
                                     open(os.path.join(REPO, _p),
                                          encoding='utf-8').read())
        if _lmods:
            import datetime as _dt
            newest = max(_lmods)
            try:
                newest_dt = _dt.datetime.strptime(newest[:10], '%Y-%m-%d')
                newest_ts = int(_dt.datetime(
                    newest_dt.year, newest_dt.month, newest_dt.day,
                    tzinfo=_dt.timezone.utc).timestamp())
                head_day_start = int(_dt.datetime.fromtimestamp(
                    head_ts, tz=_dt.timezone.utc).replace(
                        hour=0, minute=0, second=0, microsecond=0).timestamp())
                if newest_ts < head_day_start:
                    problems.append(
                        f'sitemap: newest lastmod {newest} is older than '
                        f'HEAD commit date (head_ts={head_ts}, '
                        f'newest_ts={newest_ts})')
            except ValueError:
                problems.append(f'sitemap: unparsable lastmod {newest!r}')
except Exception:
    pass  # no git (e.g. scratch export) — freshness is best-effort here

# 10. Search-index count gate (t_5486d9a1): assets/search-index.js is the single
#    source of truth for the guide count printed on the 4 search pages
#    (suche.html, en/search.html, fr/recherche.html, it/ricerca.html). On the
#    12-25 probe all 4 pages still printed 200 while the live index already
#    served 204 (51 per language) and validate_site.py had zero search-index
#    checks, so nothing could notice the drift. Fail when the printed count,
#    the language split, or the asset itself regresses.
SEARCH_PAGES = ['suche.html', 'en/search.html', 'fr/recherche.html', 'it/ricerca.html']
SEARCH_LANGS = ['de', 'en', 'fr', 'it']
try:
    import json as _json
    _idx_raw = open(os.path.join(REPO, 'assets', 'search-index.js'),
                    encoding='utf-8').read()
    _idx_m = re.search(r'window\.SEARCH_INDEX\s*=\s*(\[.*\])\s*;?\s*$', _idx_raw, re.S)
    if not _idx_m:
        problems.append('search-index: window.SEARCH_INDEX not found or not parsable')
    else:
        _entries = _json.loads(_idx_m.group(1))
        if not isinstance(_entries, list) or not _entries:
            problems.append('search-index: parsed index is empty or not a list')
        else:
            _counts = {}
            for _e in _entries:
                _counts[_e.get('l')] = _counts.get(_e.get('l'), 0) + 1
            if sorted(_counts) != sorted(SEARCH_LANGS):
                problems.append(f'search-index: languages={sorted(_counts)} '
                                f'want={sorted(SEARCH_LANGS)}')
            for _p in SEARCH_PAGES:
                _pp = os.path.join(REPO, _p)
                if not os.path.exists(_pp):
                    problems.append(f'search-index: missing search page {_p}')
                    continue
                _s = open(_pp, encoding='utf-8').read()
                _intro = re.search(r'<p class="search-intro[^"]*"[^>]*>(.*?)</p>', _s, re.S)
                if not _intro:
                    problems.append(f'{_p}: no search-intro paragraph')
                    continue
                _c = re.search(r'<strong>(\d+)\s*([^<]*?)</strong>', _intro.group(1))
                if not _c:
                    problems.append(f'{_p}: search-intro has no <strong> count')
                    continue
                _stated = int(_c.group(1))
                if _stated != len(_entries):
                    problems.append(f'{_p}: search-intro states {_stated} {_c.group(2).strip()} '
                                    f'but assets/search-index.js holds {len(_entries)} entries')
            print('search-index gate: {} entries [{}]'.format(
                len(_entries), ', '.join(f'{k}={v}' for k, v in sorted(_counts.items()))))
except Exception as _idx_exc:
    problems.append(f'search-index: gate failed to read assets/search-index.js: {_idx_exc!r}')

print(f'checked {len(files)} pages')
if problems:
    print(f'{len(problems)} PROBLEM(S):')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('ALL OK')
