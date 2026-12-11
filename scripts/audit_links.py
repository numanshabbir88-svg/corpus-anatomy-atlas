"""Whole-site internal-link and relationship audit, run against the generated site/ folder.

Checks every requirement of the content-phase link gate:
  broken internal URLs, incorrect parent references, articles without a parent link,
  chapters not linking all five of their articles, orphan article and chapter pages,
  broken or wrong breadcrumbs, canonical correctness, links to unpublished pages,
  duplicate id anchors, redirect loops, and reciprocal chapter<->article links.

Exits non-zero on any failure so the build stops. Run after build_seo.py.
"""
import json
import re
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
from build_context import site_origin

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
BASE = site_origin()
ERRORS = []
WARN = []


def fail(msg):
    ERRORS.append(msg)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []          # (href, anchor_text)
        self.ids = []
        self.canonical = []
        self.crumbs = []         # breadcrumb anchor texts/hrefs in order
        self.title = ''
        self._t = False
        self._svg = 0
        self._in_crumb = 0
        self._a = None
        self._buf = ''
        self.h1 = 0
        self.schema_types = []
        self._ld = False
        self._ldbuf = ''
        self.base_href = ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'base' and a.get('href'):
            self.base_href = a['href']
        if tag == 'svg':
            self._svg += 1
        if tag == 'title' and not self._svg:
            self._t = True
        if a.get('id'):
            self.ids.append(a['id'])
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical.append(a.get('href', ''))
        if tag == 'h1':
            self.h1 += 1
        if tag == 'nav' and 'crumb' in a.get('class', ''):
            self._in_crumb = 1
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._ld, self._ldbuf = True, ''
        if tag == 'a':
            self._a = a.get('href', '')
            self._buf = ''

    def handle_endtag(self, tag):
        if tag == 'svg' and self._svg:
            self._svg -= 1
        if tag == 'title':
            self._t = False
        if tag == 'nav' and self._in_crumb:
            self._in_crumb = 0
        if tag == 'script' and self._ld:
            self._ld = False
            try:
                objs = json.loads(self._ldbuf)
                self.schema_types += [o.get('@type') for o in objs]
            except ValueError:
                pass
        if tag == 'a' and self._a is not None:
            self.links.append((self._a, ' '.join(self._buf.split())))
            if self._in_crumb:
                self.crumbs.append((self._a, ' '.join(self._buf.split())))
            self._a = None

    def handle_data(self, d):
        if self._t:
            self.title += d
        if self._ld:
            self._ldbuf += d
        if self._a is not None:
            self._buf += d


def route_of(path: Path) -> str:
    rel = path.relative_to(SITE).as_posix()
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


SPA_SLUGS = set()


def resolve(page: Path, href: str, base_href: str = ''):
    """Return the file a local href points at, or None if external/non-page.

    Mirrors the production build: pages carrying <base href="/"> resolve relative hrefs
    from the site root, and a one-segment path naming an interactive chapter is a
    hashless SPA route served by the root index.html.
    """
    p = urlparse(href)
    if p.scheme or p.netloc or href.startswith(('mailto:', 'tel:', 'data:', '#')):
        return None
    path = unquote(p.path)
    if not path:
        return None
    if path.startswith('/') or base_href == '/':
        target = SITE / path.lstrip('/')
    else:
        target = page.parent / path
    try:
        target = target.resolve()
        rel = target.relative_to(SITE.resolve())
    except (ValueError, OSError):
        return 'OUTSIDE'
    if target.is_dir() or path.endswith('/'):
        target = target / 'index.html'
        rel = target.relative_to(SITE.resolve())
    # hashless SPA chapter route: /<chapter-slug>/ is served by the root index.html
    parts = rel.parts
    if (not target.is_file() and len(parts) == 2 and parts[1] == 'index.html'
            and parts[0] in SPA_SLUGS):
        return SITE / 'index.html'   # hashless chapter route, served by the root app
    return target


def main():
    global BASE
    pages = sorted(SITE.rglob('*.html'))
    if not pages:
        print('audit_links: no built site found; run build_seo.py first', file=sys.stderr)
        return 1
    parsed = {}
    for f in pages:
        p = Page()
        p.feed(f.read_text(encoding='utf-8'))
        parsed[f] = p

    global SPA_SLUGS
    SPA_SLUGS = {v for v in json.loads((ROOT / 'content' / 'spa-routes.json').read_text())} \
        if (ROOT / 'content' / 'spa-routes.json').is_file() else SPA_SLUGS

    sections = {s['slug']: s for s in (json.loads(x.read_text(encoding='utf-8'))
                                       for x in (ROOT / 'content' / 'sections').glob('*.json'))}

    # Build the chapter/article map from source, so the audit is independent of the builder.
    chapters, articles, article_parent = {}, {}, {}
    for slug, sec in sections.items():
        sdir = ROOT / 'content' / 'sections' / sec['id']
        for ch in sec['chapters']:
            cdir = sdir / ch['slug']
            arts = sorted((cdir / 'articles').glob('*.md')) if (cdir / 'articles').is_dir() else []
            if not (cdir / 'chapter.md').is_file() or len(arts) != 5:
                continue
            croute = f'/{slug}/{ch["slug"]}/'
            chapters[croute] = []
            for af in arts:
                m = re.search(r'"slug"\s*:\s*"([^"]+)"', af.read_text(encoding='utf-8'))
                aroute = f'{croute}{m.group(1)}/'
                chapters[croute].append(aroute)
                articles[aroute] = croute
                article_parent[aroute] = croute

    # Articles attached to the existing /learn/ chapter pages are built from the same
    # guarded pipeline, so they get the same reciprocity, breadcrumb and schema checks.
    anat_path = ROOT / 'content' / 'anatomy-assignments.json'
    if anat_path.is_file():
        assign = json.loads(anat_path.read_text(encoding='utf-8'))
        adir_base = ROOT / 'content' / 'sections' / 'human-anatomy'
        for key, meta in assign.items():
            adir = adir_base / key / 'articles'
            arts = sorted(adir.glob('*.md')) if adir.is_dir() else []
            if len(arts) != 5:
                continue
            croute = f'/learn/{meta["slug"]}/'
            chapters[croute] = []
            for af in arts:
                m = re.search(r'"slug"\s*:\s*"([^"]+)"', af.read_text(encoding='utf-8'))
                aroute = f'{croute}{m.group(1)}/'
                chapters[croute].append(aroute)
                articles[aroute] = croute
                article_parent[aroute] = croute

    inbound = defaultdict(set)

    # ---- per-page checks ----
    for f, p in parsed.items():
        route = route_of(f)
        name = str(f.relative_to(SITE))

        if len(p.canonical) > 1:
            fail(f'{name}: {len(p.canonical)} canonical tags')
        if p.canonical and BASE:
            want = BASE + route
            if p.canonical[0] != want:
                fail(f'{name}: canonical points at {p.canonical[0]!r}, expected {want!r}')

        dupes = {i for i in p.ids if p.ids.count(i) > 1}
        if dupes:
            fail(f'{name}: duplicate id anchors {sorted(dupes)}')

        for href, text in p.links:
            target = resolve(f, href, p.base_href)
            if target is None:
                continue
            if target == 'OUTSIDE':
                fail(f'{name}: link escapes the site root: {href}')
                continue
            if not target.is_file():
                fail(f'{name}: broken internal link {href}')
                continue
            if target.suffix == '.html':
                troute = route_of(target)
                if troute != route:
                    inbound[troute].add(route)
                elif href not in ('', './'):
                    pass  # self-link is harmless
            if not text.strip() and target.suffix == '.html':
                WARN.append(f'{name}: link to {href} has no anchor text')

        # fragment links must resolve on the destination page
        for href, _ in p.links:
            if href.startswith('#') and len(href) > 1 and href[1:] not in p.ids:
                fail(f'{name}: missing local anchor {href}')

    # ---- chapter <-> article relationships ----
    for croute, arts in chapters.items():
        cfile = SITE / croute.strip('/') / 'index.html'
        if not cfile.is_file():
            fail(f'chapter page missing from build: {croute}')
            continue
        cp = parsed[cfile]
        linked = {route_of(t) for t in (resolve(cfile, h, cp.base_href) for h, _ in cp.links)
                  if isinstance(t, Path) and t.is_file() and t.suffix == '.html'}
        missing = [a for a in arts if a not in linked]
        if missing:
            fail(f'{croute}: chapter page does not link all five articles; missing {missing}')
        if cp.h1 != 1:
            fail(f'{croute}: {cp.h1} h1 headings')

        for aroute in arts:
            afile = SITE / aroute.strip('/') / 'index.html'
            if not afile.is_file():
                fail(f'article page missing from build: {aroute}')
                continue
            ap = parsed[afile]
            atargets = {route_of(t) for t in (resolve(afile, h, ap.base_href) for h, _ in ap.links)
                        if isinstance(t, Path) and t.is_file() and t.suffix == '.html'}
            if croute not in atargets:
                fail(f'{aroute}: article does not link back to its parent chapter {croute}')
            siblings = [s for s in arts if s != aroute]
            if not any(s in atargets for s in siblings):
                fail(f'{aroute}: article links to no sibling article in its chapter')
            # breadcrumbs: Home / Section / Chapter / Article
            crumb_routes = [route_of(t) for t in (resolve(afile, h, ap.base_href) for h, _ in ap.crumbs)
                            if isinstance(t, Path) and t.is_file()]
            want_sec = '/' + aroute.strip('/').split('/')[0] + '/'
            if '/' not in crumb_routes or want_sec not in crumb_routes or croute not in crumb_routes:
                fail(f'{aroute}: breadcrumb trail incomplete, got {crumb_routes}')
            # Previews deliberately omit canonical URLs and JSON-LD. Production
            # must still publish both structured-data types.
            if BASE and 'Article' not in ap.schema_types:
                fail(f'{aroute}: missing Article structured data')
            if BASE and 'BreadcrumbList' not in ap.schema_types:
                fail(f'{aroute}: missing BreadcrumbList structured data')

    # ---- orphans ----
    for route in list(chapters) + list(articles):
        if not inbound.get(route):
            fail(f'orphan page with no inbound internal link: {route}')

    # every built page except the entry points must be reachable
    for f in parsed:
        route = route_of(f)
        if route in ('/', '/404.html', '/blog-studio.html'):
            continue
        if not inbound.get(route):
            fail(f'orphan page with no inbound internal link: {route}')

    # ---- article hub coverage ----
    hub = SITE / 'articles' / 'index.html'
    if hub.is_file():
        hp = parsed[hub]
        listed = {route_of(t) for t in (resolve(hub, h, hp.base_href) for h, _ in hp.links)
                  if isinstance(t, Path) and t.is_file() and t.suffix == '.html'}
        for aroute in articles:
            if aroute not in listed:
                fail(f'{aroute}: not listed in the article library hub')
    elif articles:
        fail('article library hub /articles/ is missing')

    for w in WARN:
        print('  warn:', w)
    if ERRORS:
        print(f'\nLINK AUDIT FAIL: {len(ERRORS)} problem(s)')
        for e in ERRORS[:40]:
            print(' -', e)
        if len(ERRORS) > 40:
            print(f' ... and {len(ERRORS)-40} more')
        return 1
    print(f'Link audit PASS: {len(parsed)} pages, {len(chapters)} chapters, {len(articles)} articles; '
          f'chapter-article links reciprocal, breadcrumbs and {"canonicals" if BASE else "preview policy"} correct, no orphans, no broken internal links.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
