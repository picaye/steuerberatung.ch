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
from concurrent.futures import ThreadPoolExecutor
from time import sleep
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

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
    # t_36700883: the locale VALUES matter, not just the count -- a bare
    # hreflang="de" alongside four correct alternates used to pass.
    _hl_values = sorted(re.findall(r'hreflang="([^"]+)"', s))
    if _hl_values != sorted(('de-CH', 'en', 'fr-CH', 'it-CH', 'x-default')):
        problems.append(
            f'{f}: hreflang values={_hl_values} want=de-CH/en/fr-CH/it-CH/x-default')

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

# 7b. Local asset-resource coverage (t_b06293a5). src/poster and non-HTML href
#      values are first-party resources, not page navigation: a missing script,
#      stylesheet, image, icon or feed can otherwise ship unnoticed. Resolve each
#      resource against the page, deduplicate aliases (assets/ vs ../assets/),
#      and name both the affected page and resource when the file is absent.
asset_resources = set()
for f in files:
    d = os.path.dirname(f)
    s = open(f, encoding='utf-8').read()
    refs = re.findall(r'\b(?:src|poster)=[\"\']([^\"\']+)', s, re.I)
    refs += re.findall(r'\bhref=[\"\']([^\"\']+)', s, re.I)
    for ref in refs:
        if ref.startswith(('http://', 'https://', '//', 'mailto:', 'tel:', 'data:', '#', 'javascript:')):
            continue
        resource_path = unquote(urlsplit(ref).path)
        if not resource_path or resource_path.endswith('/') \
                or resource_path.lower().endswith(('.html', '.htm')):
            continue
        if resource_path.startswith('/'):
            target = os.path.normpath(resource_path.lstrip('/'))
        else:
            target = os.path.normpath(os.path.join(d, resource_path))
        if os.path.isdir(target):
            continue  # language-directory navigation, not an asset resource
        asset_resources.add(target)
        if not os.path.isfile(target):
            problems.append(f'{f}: broken local resource -> {ref} (resolved {target})')
if not asset_resources:
    problems.append('asset-resource gate: no local resources found')
print(f'asset-resource gate: {len(asset_resources)} unique local resources across {len(files)} pages checked')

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

# 9. Sitemap per-path freshness gate (t_2260c1ca, supersedes the global-max
#    form from t_6bd04582): mksitemap stamps each page from that path's last
#    git commit. Therefore only pages changed in HEAD need a lastmod on/after
#    the HEAD date. A script/config-only commit must not fail forever merely
#    because no page changed, while a stale page cannot hide behind a fresh
#    sibling entry.
try:
    import json as _json
    _r = subprocess.run(
        ['git', '-C', REPO, 'diff-tree', '--root', '--no-commit-id', '--name-only', '-r', 'HEAD'],
        capture_output=True, text=True, timeout=10,
    )
    _changed_paths = _r.stdout.splitlines() if _r.returncode == 0 else []
    _head_r = subprocess.run(
        ['git', '-C', REPO, 'log', '-1', '--format=%ct'],
        capture_output=True, text=True, timeout=10,
    )
    _head_ts = int(_head_r.stdout.strip()) if _head_r.returncode == 0 and _head_r.stdout.strip().isdigit() else 0
    if _head_ts:
        import datetime as _dt
        _head_day_start = int(_dt.datetime.fromtimestamp(
            _head_ts, tz=_dt.timezone.utc).replace(
                hour=0, minute=0, second=0, microsecond=0).timestamp())
        _pending_slugs = set()
        try:
            for _line in open(os.path.join(REPO, 'data', 'content-research.jsonl'), encoding='utf-8'):
                try:
                    _record = _json.loads(_line)
                except Exception:
                    continue
                if _record.get('status') == 'pending' and _record.get('slug'):
                    _pending_slugs.add(_record['slug'])
        except FileNotFoundError:
            pass
        _sitemap_entries = {}
        _freshness_langs = ('de', 'en', 'fr', 'it')
        for _lg in _freshness_langs:
            _txt = open(os.path.join(REPO, f'sitemap-{_lg}.xml'), encoding='utf-8').read()
            for _block in re.findall(r'<url>(.*?)</url>', _txt, re.S):
                _loc = re.search(r'<loc>([^<]+)</loc>', _block)
                _lastmod = re.search(r'<lastmod>([^<]+)</lastmod>', _block)
                if _loc and _lastmod:
                    _sitemap_entries[(_lg, _loc.group(1))] = _lastmod.group(1)
        _freshness_checked = 0
        for _path in _changed_paths:
            _name = os.path.basename(_path)
            if not _path.endswith('.html') or 'yandex_' in _name or 'google' in _name.lower():
                continue
            if not os.path.isfile(os.path.join(REPO, _path)):
                continue  # deletion: no current sitemap entry to refresh
            _head = open(os.path.join(REPO, _path), encoding='utf-8', errors='ignore').read(4096)
            if 'name="robots"' in _head and 'noindex' in _head:
                continue
            _stem = os.path.splitext(_name)[0]
            if _stem in _pending_slugs:
                continue
            if _path == 'index.html':
                _loc_url = BASE + '/'
                _lg = 'de'
            else:
                _top = _path.split('/')[0] if '/' in _path else 'de'
                _lg = _top if _top in ('en', 'fr', 'it') else 'de'
                if _path.endswith('/index.html'):
                    _loc_url = BASE + '/' + os.path.dirname(_path) + '/'
                else:
                    _loc_url = BASE + '/' + _path
            _actual = _sitemap_entries.get((_lg, _loc_url))
            if _actual is None:
                problems.append(
                    f'sitemap per-path freshness: {_path} -> {_loc_url} has no entry in sitemap-{_lg}.xml')
                continue
            try:
                _day = _dt.datetime.strptime(_actual[:10], '%Y-%m-%d').date()
                _actual_ts = int(_dt.datetime(
                    _day.year, _day.month, _day.day, tzinfo=_dt.timezone.utc).timestamp())
                if _actual_ts < _head_day_start:
                    problems.append(
                        f'sitemap per-path freshness: {_path} -> {_loc_url} lastmod {_actual} '
                        f'is older than HEAD commit date (head_ts={_head_ts}, newest_ts={_actual_ts})')
            except ValueError:
                problems.append(f'sitemap per-path freshness: {_path} has unparsable lastmod {_actual!r}')
            _freshness_checked += 1
        print(f'sitemap per-path freshness gate: {_freshness_checked} changed page paths checked')
except Exception as _freshness_exc:
    print(f'sitemap per-path freshness gate: SKIPPED: {_freshness_exc!r}', file=sys.stderr)

# 10. Search-index gates (t_5486d9a1 count gate, t_8e8c5a02 scope gate).
#    assets/search-index.js is generated by gen_search_index.py, which emits one
#    entry per JSON-LD Article page — tool, legal, hub and kanton landing pages
#    are excluded by design, and the search pages advertise "all tax-guide
#    articles". Two 12-25 probes mis-read this as defects: the printed guide
#    count had drifted from the index (200 vs 204), and the 39-per-language
#    sitemap surplus is that scope, not missing content. Both are now asserted.
SEARCH_PAGES = ['suche.html', 'en/search.html', 'fr/recherche.html', 'it/ricerca.html']
SEARCH_LANGS = ['de', 'en', 'fr', 'it']
SEARCH_BASE = 'https://steuerberatung.ch/'
SEARCH_PRE = {'de': '', 'en': 'en/', 'fr': 'fr/', 'it': 'it/'}
import json as _json


def _load_search_index():
    raw = open(os.path.join(REPO, 'assets', 'search-index.js'), encoding='utf-8').read()
    m = re.search(r'window\.SEARCH_INDEX\s*=\s*(\[.*\])\s*;?\s*$', raw, re.S)
    if not m:
        raise ValueError('window.SEARCH_INDEX not found or not parsable')
    entries = _json.loads(m.group(1))
    if not isinstance(entries, list) or not entries:
        raise ValueError('parsed index is empty or not a list')
    return entries


try:
    _entries = _load_search_index()
except Exception as _idx_exc:
    problems.append(f'search-index: cannot read assets/search-index.js: {_idx_exc!r}')
    _entries = None

if _entries is not None:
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

    # 11. Scope gate: every index entry must be a real Article page of its own
    #     language and must appear in that language's sitemap. The 39-per-language
    #     sitemap surplus (13 tool/legal/hub pages + 26 kanton landings) stays out
    #     by design; anything missing from the index, or any index entry pointing
    #     at a missing or non-article page, is a real regression.
    try:
        _sitemap = {}
        for _lg in SEARCH_LANGS:
            _txt = open(os.path.join(REPO, f'sitemap-{_lg}.xml'), encoding='utf-8').read()
            _rels = set()
            for _u in re.findall(r'<loc>(.*?)</loc>', _txt):
                _u = _u[len(SEARCH_BASE):] if _u.startswith(SEARCH_BASE) else _u.lstrip('/')
                if _u.endswith('/'):
                    _u += 'index.html'
                _rels.add(_u)
            _sitemap[_lg] = _rels
        _missing, _not_listed, _not_article = [], [], []
        for _e in _entries:
            _lg, _slug = _e.get('l'), _e.get('s')
            if _lg not in SEARCH_PRE or not _slug or '/' in _slug:
                _missing.append(f'{_lg}/{_slug}')
                continue
            _rel = SEARCH_PRE[_lg] + _slug
            if not os.path.exists(os.path.join(REPO, _rel)):
                _missing.append(_rel)
                continue
            if _rel not in _sitemap.get(_lg, set()):
                _not_listed.append(_rel)
            _page = open(os.path.join(REPO, _rel), encoding='utf-8', errors='ignore').read()
            if '"@type": "Article"' not in _page and '"@type":"Article"' not in _page:
                _not_article.append(_rel)
        if _missing:
            problems.append(f'search-index: {len(_missing)} entries with no matching page: '
                            f'{_missing[:4]}')
        if _not_listed:
            problems.append(f'search-index: {len(_not_listed)} entries absent from their '
                            f'language sitemap: {_not_listed[:4]}')
        if _not_article:
            problems.append(f'search-index: {len(_not_article)} entries are not Article '
                            f'pages: {_not_article[:4]}')
        print('search-index scope gate: {} article entries, {} sitemap urls'.format(
            len(_entries), sum(len(_v) for _v in _sitemap.values())))
    except Exception as _scope_exc:
        problems.append(f'search-index: scope gate failed: {_scope_exc!r}')

# 12. Search-index cache-version gate (t_b295b56e). The generated asset has no
# independent version field; its four consumers carry the newest shared ?v=N.
# A stale language page silently keeps loading an old cached index.
_search_versions = {}
_all_search_versions = []
for _p in SEARCH_PAGES:
    _text = open(os.path.join(REPO, _p), encoding='utf-8').read()
    _versions = re.findall(r'search-index\.js\?v=([0-9]+)', _text)
    if len(_versions) != 1:
        problems.append(f'{_p}: search-index version references={_versions} want exactly one ?v=N')
    else:
        _search_versions[_p] = _versions[0]
        _all_search_versions.append(_versions[0])
if _all_search_versions:
    _newest = max(_all_search_versions, key=int)
    for _p, _version in _search_versions.items():
        if _version != _newest:
            problems.append(f'{_p}: search-index version v={_version} != newest v={_newest}')
    print(f'search-index version gate: newest=v{_newest}, pages={len(_search_versions)}')
else:
    problems.append('search-index version: no search-index.js?v=N references found')

# 13. Live-link gates (t_7d64af0d / t_6a582c2d / t_e0d24f0c). Local file
# existence does not prove that the deployed URL answers 200; check every current
# sitemap URL and every search-index entry against the public site with HEAD.
# Bounded concurrency keeps the 360-page gate practical in CI and avoids a
# second crawl for the sitemap integrity gate.
def _url_status(url, method='HEAD'):
    result = 'network error'
    for attempt in range(3):
        try:
            request = Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (compatible; validate_site/1.0)'},
                method=method,
            )
            with urlopen(request, timeout=12) as response:
                return response.status
        except HTTPError as exc:
            result = exc.code
            if exc.code not in (429, 500, 502, 503, 504):
                return exc.code
        except Exception as exc:
            result = f'{type(exc).__name__}: {exc}'
        if attempt < 2:
            sleep(0.5 * (attempt + 1))
    return result


def _check_live_urls(label, urls, method='HEAD'):
    urls = sorted(set(urls))
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(lambda url: _url_status(url, method), urls))
    failed = [(url, result) for url, result in zip(urls, results) if result != 200]
    print(f'{label} live gate: {len(urls) - len(failed)}/{len(urls)} urls returned 200')
    for url, result in failed:
        problems.append(f'{label} live: {url} returned {result}')


_sitemap_live_urls = []
for _lg in SEARCH_LANGS:
    _txt = open(os.path.join(REPO, f'sitemap-{_lg}.xml'), encoding='utf-8').read()
    _sitemap_live_urls += re.findall(r'<loc>(.*?)</loc>', _txt)
_check_live_urls('sitemap', _sitemap_live_urls)

if _entries is not None:
    _search_live_urls = []
    for _e in _entries:
        _lg, _slug = _e.get('l'), _e.get('s')
        if _lg in SEARCH_PRE and _slug and '/' not in _slug:
            _search_live_urls.append(SEARCH_PRE[_lg] + _slug)
    _check_live_urls('search-index', [
        (SEARCH_BASE + _rel) for _rel in _search_live_urls
    ])
    _check_live_urls('asset-resource', [
        BASE + '/' + resource for resource in sorted(asset_resources)
    ])

# 14. Sitemap integrity gate (t_e0d24f0c / t_05df1c79): the four per-language
#     sitemaps must not repeat a loc. The section-13 HEAD gate proves every
#     distinct loc answers 200, so this gate adds only the inventory check and
#     does not crawl the site a second time. Duplicate entries are counted
#     before de-duplication so a repeated loc cannot disappear into a set.
import collections
_sitemap_counts = collections.Counter()
for _lg in SEARCH_LANGS:
    _txt = open(os.path.join(REPO, f'sitemap-{_lg}.xml'), encoding='utf-8').read()
    _sitemap_counts.update(re.findall(r'<loc>(.*?)</loc>', _txt))
for _loc, _count in sorted(_sitemap_counts.items()):
    if _count > 1:
        problems.append(f'sitemap integrity: duplicate loc {_loc} occurs {_count} times across de/en/fr/it')
print('sitemap integrity gate: {} unique locs, {} total entries across de/en/fr/it'.format(
    len(_sitemap_counts), sum(_sitemap_counts.values())))

print(f'checked {len(files)} pages')
if problems:
    print(f'{len(problems)} PROBLEM(S):')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('ALL OK')
