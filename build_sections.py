"""Static generator for the non-anatomy educational sections and the article library.

Called from build_seo.py (which supplies the shared page chrome) so that every page it
writes gets the same header, footer, canonical/noindex policy, sitemap entry, AdSense
loader and CSP handling as the rest of the atlas.

Source layout (all hand-written, all original):
  content/sources.json                      verified reference registry
  content/sections/<section>.json           section meta + approved chapter inventory
  content/sections/<section>/<chapter>/chapter.md
  content/sections/<section>/<chapter>/diagram.svg
  content/sections/<section>/<chapter>/articles/<n>-<slug>.md

A .md file is a JSON front-matter block between '---' lines followed by a small Markdown
subset: '## ' and '### ' headings, paragraphs, '- ' bullets, [text](/path/) links and
**bold**. A chapter is published only when its chapter.md, diagram.svg and exactly five
articles exist and pass validation; otherwise it is listed as "in preparation" (text,
not a link), so no thin or empty page is ever generated.

Output routes:
  /<section>/                     section landing page
  /<section>/<chapter>/           chapter page
  /<section>/<chapter>/<article>/ article page
  /articles/                      central article library (all sections + legacy blog)
"""
import json
import re
from html import escape as _esc
from pathlib import Path

WORD = re.compile(r"\b[\w’'-]+\b")
MIN_ARTICLE_WORDS = 700
MIN_CHAPTER_WORDS = 600


def E(value):
    return _esc(str(value or ''), quote=True)


def words(text):
    return len(WORD.findall(re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)))


def read_md(path):
    raw = path.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    if not m:
        raise SystemExit(f'{path}: missing JSON front matter')
    try:
        front = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        raise SystemExit(f'{path}: invalid front matter JSON: {exc}')
    return front, m.group(2).strip()


def inline(text, rel):
    """Escape text, then render [label](/path/) links and **bold**."""
    out, pos = [], 0
    for m in re.finditer(r'\[([^\]]+)\]\(([^)\s]+)\)', text):
        out.append(E(text[pos:m.start()]))
        href = m.group(2)
        if href.startswith('/'):
            href = rel(href)
            out.append(f'<a href="{E(href)}">{E(m.group(1))}</a>')
        else:
            out.append(f'<a href="{E(href)}" rel="noopener noreferrer">{E(m.group(1))}</a>')
        pos = m.end()
    out.append(E(text[pos:]))
    html = ''.join(out)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def render_body(body, rel):
    """Return (html, toc[(id, heading)], internal_links[list of root paths])."""
    html, toc, links = [], [], re.findall(r'\]\((/[^)\s]*)\)', body)
    para, bullets, open_section = [], [], False
    used = set()

    def flush():
        nonlocal para, bullets
        if para:
            html.append('<p>' + inline(' '.join(para), rel) + '</p>')
            para = []
        if bullets:
            html.append('<ul>' + ''.join(f'<li>{inline(b, rel)}</li>' for b in bullets) + '</ul>')
            bullets = []

    for line in body.split('\n'):
        s = line.strip()
        if not s:
            flush()
            continue
        if s.startswith('## '):
            flush()
            if open_section:
                html.append('</section>')
            heading = s[3:].strip()
            sid = slugify(heading)[:60] or 'section'
            while sid in used:
                sid += '-x'
            used.add(sid)
            toc.append((sid, heading))
            html.append(f'<section id="{sid}" class="blog-sec"><h2>{inline(heading, rel)}</h2>')
            open_section = True
        elif s.startswith('### '):
            flush()
            html.append(f'<h3>{inline(s[4:].strip(), rel)}</h3>')
        elif s.startswith('- '):
            if para:
                html.append('<p>' + inline(' '.join(para), rel) + '</p>')
                para = []
            bullets.append(s[2:].strip())
        else:
            if bullets:
                flush()
            para.append(s)
    flush()
    if open_section:
        html.append('</section>')
    return ''.join(html), toc, links


def relative_from(depth):
    prefix = '../' * depth

    def rel(path):
        clean = path.lstrip('/')
        return (prefix + clean) if clean else (prefix or './')
    return rel


_STATE = None


def _state(root):
    """Shared validation state, so an attached section loaded before the main
    build still shares the global uniqueness checks with everything else."""
    global _STATE
    if _STATE is None:
        _STATE = {'sources': json.loads((root / 'content' / 'sources.json').read_text(encoding='utf-8')),
                  'titles': set(), 'desc': set(), 'paras': {}, 'attached': None}
    return _STATE


def _unique(st, kind, value, where):
    store = st['titles'] if kind == 'title' else st['desc']
    if value in store:
        raise SystemExit(f'{where}: duplicate {kind} {value!r}')
    store.add(value)


def _check_meta(st, where, title, desc):
    full = title if len(title) == 55 else f'{title} | Corpus'
    if not 30 <= len(full) <= 70:
        raise SystemExit(f'{where}: SEO title must be 30-70 chars with suffix, got {len(full)}: {full!r}')
    if not 120 <= len(desc) <= 160:
        raise SystemExit(f'{where}: description must be 120-160 chars, got {len(desc)}')
    _unique(st, 'title', full, where)
    _unique(st, 'desc', desc, where)


def _check_paragraphs(st, where, body):
    for para in re.split(r'\n\s*\n', body):
        para = ' '.join(para.split())
        if len(para) > 120 and not para.startswith(('#', '- ')):
            if para in st['paras']:
                raise SystemExit(f'{where}: paragraph duplicated from {st["paras"][para]}')
            st['paras'][para] = where


def _source_list(st, ids, where):
    out = []
    for sid in ids:
        if sid not in st['sources']:
            raise SystemExit(f'{where}: unknown source id {sid!r}')
        out.append(st['sources'][sid])
    if sum(1 for s in out if s.get('use') == 'cite') < 2:
        raise SystemExit(f'{where}: needs at least two citable verified sources')
    return out


def _read_articles(root, st, art_files, where, route_prefix):
    """Validate and load a chapter's article files. Shared by both section kinds."""
    out = []
    for af in art_files:
        front, body = read_md(af)
        aw = f'{where}/{af.name}'
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', front.get('slug', '')):
            raise SystemExit(f'{aw}: invalid slug')
        n = words(body)
        if n < MIN_ARTICLE_WORDS:
            raise SystemExit(f'{aw}: {n} words; a finished article needs at least {MIN_ARTICLE_WORDS}')
        if body.count('\n## ') + body.startswith('## ') < 3:
            raise SystemExit(f'{aw}: needs at least three H2 sections')
        faqs = front.get('faqs')
        if faqs is not None:
            if not isinstance(faqs, list) or len(faqs) != 5:
                raise SystemExit(f'{aw}: FAQs must contain exactly five question-answer pairs')
            seen = set()
            for item in faqs:
                if not isinstance(item, dict):
                    raise SystemExit(f'{aw}: invalid FAQ item')
                q, answer = item.get('question'), item.get('answer')
                if (not isinstance(q, str) or not isinstance(answer, str) or
                    not 10 <= len(q.strip()) <= 200 or not q.strip().endswith('?') or
                    not 20 <= len(answer.strip()) <= 600 or '<' in q + answer or '>' in q + answer):
                    raise SystemExit(f'{aw}: invalid FAQ question or answer')
                key = ' '.join(q.lower().split())
                if key in seen:
                    raise SystemExit(f'{aw}: duplicate FAQ question')
                seen.add(key)
            if any(slugify(line[3:].strip())[:60] == 'frequently-asked-questions'
                   for line in body.splitlines() if line.startswith('## ')):
                raise SystemExit(f'{aw}: FAQ heading is reserved')
        _check_meta(st, aw, front['title'], front['description'])
        _check_paragraphs(st, aw, body)
        out.append(dict(front=front, body=body, words=n, file=str(af.relative_to(root)),
                        srcs=_source_list(st, front['sources'], aw),
                        route=f'{route_prefix}{front["slug"]}/'))
    return out


def load_attached(root, chapters):
    """Phase A for an attached section: validate the five articles written for each
    existing chapter page and return them, without writing any HTML. build_seo calls
    this before it generates those chapter pages, so each page can link its articles."""
    st = _state(root)
    if st['attached'] is not None:
        return st['attached']
    base = root / 'content' / 'sections' / 'human-anatomy'
    found = {}
    for chap in chapters:
        adir = base / chap['key'] / 'articles'
        if not adir.is_dir():
            continue
        files = sorted(adir.glob('*.md'))
        if len(files) != 5:
            continue
        found[chap['key']] = _read_articles(root, st, files, f'human-anatomy/{chap["key"]}',
                                            f'/learn/{chap["slug"]}/')
    st['attached'] = found
    return found


def build(root, h):
    """Build every section page. `h` supplies build_seo helpers: document, url, base,
    write. Returns a dict with page records, output dirs and validation stats."""
    content = root / 'content'
    sources = json.loads((content / 'sources.json').read_text(encoding='utf-8'))
    sections = sorted((json.loads(p.read_text(encoding='utf-8')) for p in (content / 'sections').glob('*.json')),
                      key=lambda s: s.get('order', 99))
    document, url, base, write = h['document'], h['url'], h['base'], h['write']

    pages, all_articles, published_sections = [], [], []
    st = _state(root)

    def check_meta(where, title, desc):
        _check_meta(st, where, title, desc)

    def check_paragraphs(where, body):
        _check_paragraphs(st, where, body)

    def source_list(ids, where):
        return _source_list(st, ids, where)

    def refs_html(items, updated, rel):
        lis = ''.join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener noreferrer">{E(s["title"])} ↗</a></li>' for s in items)
        return (f'<section id="sources" class="content-section sources"><div class="eyebrow">References</div>'
                f'<h2>References and further reading</h2><ul>{lis}</ul>'
                f'<p class="disclaimer">Educational content for study, not medical advice. Text and diagrams are original to Corpus Anatomy Atlas; the references support the facts but no text or figures were copied from them. Updated {E(updated)}. '
                f'<a href="{rel("/about.html")}#contact">Send an editorial correction</a>.</p></section>')

    def crumbs_html(items):
        parts = []
        for i, (name, href) in enumerate(items):
            parts.append(f'<span aria-current="page">{E(name)}</span>' if i == len(items) - 1 else f'<a href="{E(href)}">{E(name)}</a>')
        return '<nav class="crumb shell" aria-label="Breadcrumb">' + '<i aria-hidden="true">/</i>'.join(parts) + '</nav>'

    def ld(objs):
        if not base:
            return ''
        return '<script type="application/ld+json">' + json.dumps(objs, separators=(',', ':')).replace('<', '\\u003c') + '</script>'

    def crumb_ld(items):
        return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': url(p)} for i, (n, p) in enumerate(items)]}

    def faq_html(front):
        faqs = front.get('faqs', [])
        if not faqs:
            return ''
        pairs = ''.join(f'<dt>{E(item["question"])}</dt><dd>{E(item["answer"])}</dd>' for item in faqs)
        return f'<section id="frequently-asked-questions" class="content-section article-faq"><div class="eyebrow">Quick review</div><h2>Frequently asked questions</h2><dl>{pairs}</dl></section>'

    def faq_schema(front):
        faqs = front.get('faqs', [])
        if not faqs:
            return []
        return [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': item['question'],
             'acceptedAnswer': {'@type': 'Answer', 'text': item['answer']}} for item in faqs]}]

    def visual_plate(render, depth):
        """A conceptual image; curated links remain usable without JavaScript."""
        prefix = '../' * depth
        image = render['image']
        if not re.fullmatch(r'[a-z0-9-]+', image):
            raise SystemExit(f'invalid illustration name: {image}')
        marks, lines = [], []
        for spot in render.get('hotspots', []):
            x, y = spot['point']
            lx, ly = spot['label']
            if not all(isinstance(v, (int, float)) and 0 <= v <= 100 for v in (x, y, lx, ly)):
                raise SystemExit(f'{image}: invalid hotspot coordinates')
            target = spot['href']
            if not re.fullmatch(r'/[a-z0-9/-]+(?:#[a-z0-9-]+)?', target):
                raise SystemExit(f'{image}: invalid hotspot destination {target}')
            lines.append(f'<line x1="{lx}" y1="{ly}" x2="{x}" y2="{y}"/><circle cx="{x}" cy="{y}" r="0.8"/>')
            marks.append(f'<a class="visual-label" href="{E(prefix + target.lstrip("/"))}" '
                         f'style="left:{lx}%;top:{ly}%">{E(spot["name"])}</a>')
        overlay = ('<svg class="visual-leaders" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
                   + ''.join(lines) + '</svg>' + ''.join(marks)) if marks else ''
        hint = '<span class="visual-hint">Select a label to explore the topic.</span>' if marks else ''
        return (f'<figure class="plate render-plate visual-plate"><div class="visual-frame">'
                f'<img src="{prefix}img/medium/{E(image)}.webp" '
                f'srcset="{prefix}img/thumb/{E(image)}.webp 480w, {prefix}img/medium/{E(image)}.webp 1024w, {prefix}img/webp/{E(image)}.webp 1200w" '
                f'sizes="(max-width: 900px) 100vw, 860px" {h["dims"]("medium/" + image + ".webp")} alt="{E(render["alt"])}" loading="lazy" decoding="async">'
                f'{overlay}</div><figcaption>{E(render["caption"])} {hint}</figcaption></figure>')

    for sec in sections:
        sid = sec['slug']
        sdir = content / 'sections' / sec['id']
        published = []
        for idx, chap in enumerate(sec['chapters']):
            cdir = sdir / chap['slug']
            chap['route'] = f'/{sid}/{chap["slug"]}/'
            chap['status'] = 'not_started'
            chap['articles'] = []
            if not (cdir / 'chapter.md').is_file():
                continue
            art_files = sorted((cdir / 'articles').glob('*.md')) if (cdir / 'articles').is_dir() else []
            chap['status'] = 'in_progress'
            if len(art_files) != 5 or not (cdir / 'diagram.svg').is_file():
                continue
            front, body = read_md(cdir / 'chapter.md')
            where = f'{sid}/{chap["slug"]}'
            if words(body) < MIN_CHAPTER_WORDS:
                raise SystemExit(f'{where}: chapter body has {words(body)} words, needs {MIN_CHAPTER_WORDS}')
            check_meta(where, front['title'], front['description'])
            check_paragraphs(where, body)
            chap.update(front=front, body=body, srcs=source_list(front['sources'], where),
                        svg=(cdir / 'diagram.svg').read_text(encoding='utf-8'), chapter_words=words(body))
            chap['articles'] = _read_articles(root, st, art_files, where, chap['route'])
            chap['status'] = 'integrated'
            chap['file'] = str((cdir / 'chapter.md').relative_to(root))
            published.append(chap)

        sec['published'] = published
        if not published:
            continue
        published_sections.append(sec)

        # ---- chapter and article pages ----
        for i, chap in enumerate(published):
            f, route = chap['front'], chap['route']
            rel3 = relative_from(2)
            crumbs = [('Home', '/'), (sec['label'], f'/{sid}/'), (f['h1'] if len(f['h1']) < 60 else chap['title'], route)]
            body_html, toc, _ = render_body(chap['body'], rel3)
            structures = ''.join(f'<li><strong>{E(s["name"])}</strong> — {E(s["note"])}</li>' for s in f['structures'])
            renders = ''.join(
                f'<figure class="plate render-plate"><img src="../../img/medium/{E(r["image"])}.webp" '
                f'srcset="../../img/thumb/{E(r["image"])}.webp 480w, ../../img/medium/{E(r["image"])}.webp 1024w, ../../img/webp/{E(r["image"])}.webp 1200w" '
                f'sizes="(max-width: 900px) 100vw, 860px" {h["dims"]("medium/" + r["image"] + ".webp")} alt="{E(r["alt"])}" loading="lazy" decoding="async">'
                f'<figcaption>{E(r["caption"])}</figcaption></figure>' for r in f.get('renders', []))
            if f.get('visual_layout') == 'interactive':
                figure = ('<section id="diagram" class="visual-gallery" aria-label="Conceptual illustrations">'
                          '<div class="eyebrow">Visual guide</div><h2>Explore the illustrations</h2>'
                          + ''.join(visual_plate(r, 2) for r in f.get('renders', [])) + '</section>')
            else:
                figure = (f'<figure class="plate diagram-plate" id="diagram"><div class="diagram-visual">{chap["svg"]}</div>'
                          f'<figcaption>{E(f["caption"])}</figcaption></figure>'
                          f'<section class="diagram-key" aria-labelledby="key-h"><h2 id="key-h">Structures shown in the diagram</h2><ul>{structures}</ul></section>' + renders)
            cards = ''.join(
                f'<a class="article-card" href="{E(a["front"]["slug"])}/"><small>Article {n} · {E(a["front"]["angle"])} · {max(3, round(a["words"] / 220))} min read</small>'
                f'<strong>{E(a["front"]["h1"])}</strong><em>{E(a["front"]["description"])}</em></a>'
                for n, a in enumerate(chap['articles'], 1))
            explore = f'<section id="explore" class="content-section"><div class="eyebrow">Related articles</div><h2>Explore this chapter</h2><div class="article-cards">{cards}</div></section>'
            prev_c = published[i - 1] if i else None
            next_c = published[i + 1] if i + 1 < len(published) else None
            pager = '<nav class="chapter-pager" aria-label="Chapter navigation">' + (
                f'<a href="../{E(prev_c["slug"])}/"><small>Previous chapter</small>{E(prev_c["title"])}</a>' if prev_c else '<span></span>') + (
                f'<a class="next" href="../{E(next_c["slug"])}/"><small>Next chapter</small>{E(next_c["title"])}</a>' if next_c else '<span></span>') + '</nav>'
            toc_html = ('<a href="#diagram">Visual guide</a>' if f.get('visual_layout') == 'interactive' else '<a href="#diagram">Diagram</a>') + ''.join(f'<a href="#{t}">{E(hd)}</a>' for t, hd in toc) + '<a href="#explore">Explore this chapter</a><a href="#sources">References</a>'
            side = f'<aside class="sidebar" aria-label="On this page"><div class="side-card"><h2>On this page</h2>{toc_html}</div><div class="side-card"><div class="count">{len(published)}</div><p>published chapters in {E(sec["label"])}. <a href="../">All chapters →</a></p></div></aside>'
            hero = (f'<section class="shell hero"><div class="eyebrow">{E(sec["label"])} · Chapter {sec["chapters"].index(chap) + 1}</div>'
                    f'<h1>{E(f["h1"])}</h1><p>{E(f["lead"])}</p><p class="byline">Corpus editorial reference · Updated {E(f["updated"])}</p></section>')
            main = f'<main id="content">{figure}{body_html}{explore}{refs_html(chap["srcs"], f["updated"], rel3)}{pager}</main>'
            page = crumbs_html([(n, rel3(p)) for n, p in crumbs]) + hero + f'<div class="shell article-grid">{main}{side}</div>'
            extra = ld([{'@context': 'https://schema.org', '@type': 'LearningResource', 'name': f['h1'], 'description': f['description'],
                         'url': url(route), 'educationalLevel': 'Undergraduate', 'learningResourceType': 'Study guide',
                         'about': chap['title'], 'dateModified': f['updated'],
                         'publisher': {'@type': 'Organization', 'name': 'Corpus Anatomy Atlas'}}, crumb_ld(crumbs)])
            write(root / sid / chap['slug'] / 'index.html', document(f['title'], f['description'], route, page, depth=2, extra=extra))
            pages.append({'path': route, 'updated': f['updated']})

            for a in chap['articles']:
                af, aroute = a['front'], a['route']
                rel4 = relative_from(3)
                a_crumbs = crumbs[:2] + [(chap['title'], route), (af['h1'] if len(af['h1']) < 60 else af['title'], aroute)]
                a_html, a_toc, a_links = render_body(a['body'], rel4)
                if not a_links:
                    raise SystemExit(f'{aroute}: article needs at least one natural internal link')
                siblings = ''.join(f'<li><a href="../{E(o["front"]["slug"])}/">{E(o["front"]["h1"])}</a></li>' for o in chap['articles'] if o is not a)
                more = (f'<section id="more" class="content-section"><div class="eyebrow">Continue the chapter</div><h2>More in {E(chap["title"])}</h2>'
                        f'<ul class="more-list">{siblings}</ul><p><a class="button alt" href="../">Back to the chapter →</a></p></section>')
                objective = f'<div class="note objective"><strong>Learning objective.</strong> {E(af["objective"])}</div>'
                a_side = '<aside class="sidebar" aria-label="On this page"><div class="side-card"><h2>In this article</h2>' + ''.join(
                    f'<a href="#{t}">{E(hd)}</a>' for t, hd in a_toc) + ('<a href="#frequently-asked-questions">Frequently asked questions</a>' if af.get('faqs') else '') + '<a href="#sources">References</a><a href="#more">More in this chapter</a></div></aside>'
                a_hero = (f'<section class="shell hero article-hero"><div class="eyebrow">{E(sec["label"])} · {E(chap["title"])} · {max(3, round(a["words"] / 220))} min read</div>'
                          f'<h1>{E(af["h1"])}</h1><p>{E(af["description"])}</p><p class="byline">Corpus editorial reference · Updated {E(af["updated"])}</p></section>')
                selected = af.get('visuals', [])
                available = {r['image']: r for r in f.get('renders', [])}
                if any(image not in available for image in selected):
                    raise SystemExit(f'{aroute}: unknown chapter illustration')
                article_renders = af.get('article_renders', [])
                renders = article_renders + [available[image] for image in selected]
                article_visuals = ('<section class="visual-gallery" aria-label="Illustrations"><div class="eyebrow">Visual guide</div><h2>Explore the illustrations</h2>'
                                   + ''.join(visual_plate(render, 3) for render in renders) + '</section>') if renders else ''
                a_main = f'<main id="content">{objective}{article_visuals}{a_html}{faq_html(af)}{refs_html(a["srcs"], af["updated"], rel4)}{more}</main>'
                a_page = ('<div class="reading-track" aria-hidden="true"><span id="reading-progress"></span></div>' + crumbs_html([(n, rel4(p)) for n, p in a_crumbs])
                          + a_hero + f'<div class="shell article-grid">{a_main}{a_side}</div>')
                a_extra = ld([{'@context': 'https://schema.org', '@type': 'Article', 'headline': af['h1'], 'description': af['description'],
                               'datePublished': af['updated'], 'dateModified': af['updated'], 'url': url(aroute), 'wordCount': a['words'],
                               'author': {'@type': 'Organization', 'name': 'Corpus Anatomy Atlas'},
                               'publisher': {'@type': 'Organization', 'name': 'Corpus Anatomy Atlas'},
                               'isPartOf': {'@type': 'WebPage', 'url': url(route)},
                               **({'image': [url('/img/webp/' + r['image'] + '.webp') for r in renders]} if renders else {})}, crumb_ld(a_crumbs)] + faq_schema(af))
                html = document(af['title'], af['description'], aroute, a_page, depth=3, extra=a_extra)
                html = html.replace('<script defer src="../../../bot-loader.js?v=1"></script></body>',
                                    '<script defer src="../../../reading.js?v=33"></script><script defer src="../../../bot-loader.js?v=1"></script></body>')
                write(root / sid / chap['slug'] / af['slug'] / 'index.html', html)
                pages.append({'path': aroute, 'updated': af['updated']})
                all_articles.append({'section': sec, 'chapter': chap, 'article': a})

        # ---- section landing ----
        rel2 = relative_from(1)
        cards = ''.join(
            f'<a class="article-card" href="{E(c["slug"])}/"><small>Chapter {sec["chapters"].index(c) + 1} · 5 articles</small>'
            f'<strong>{E(c["title"])}</strong><em>{E(c["front"]["description"])}</em></a>' for c in published)
        planned = [c for c in sec['chapters'] if c not in published]
        planned_html = ''
        if planned:
            planned_html = ('<section class="content-section"><h2>Chapters in preparation</h2><p class="section-lead">These approved chapters are being written and reviewed. '
                            'They will be published only when the chapter, its diagram and all five articles are complete.</p><ol class="planned-list">'
                            + ''.join(f'<li value="{sec["chapters"].index(c) + 1}">{E(c["title"])}</li>' for c in planned) + '</ol></section>')
        body = (crumbs_html([('Home', rel2('/')), (sec['label'], './')])
                + f'<section class="shell hero"><div class="eyebrow">Educational section</div><h1>{E(sec["h1"])}</h1><p>{E(sec["intro"])}</p>'
                + f'<p class="byline">{len(published)} of {len(sec["chapters"])} chapters published · {5 * len(published)} articles</p></section>'
                + f'<main id="content" class="shell section-main"><section class="content-section"><h2>Published chapters</h2><div class="article-cards">{cards}</div></section>{planned_html}</main>')
        extra = ld([{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': sec['h1'], 'description': sec['description'], 'url': url(f'/{sid}/')},
                    crumb_ld([('Home', '/'), (sec['label'], f'/{sid}/')])])
        write(root / sid / 'index.html', document(sec['title'], sec['description'], f'/{sid}/', body, depth=1, extra=extra))
        pages.append({'path': f'/{sid}/', 'updated': max(c['front']['updated'] for c in published)})

    # ---- attached section: articles hung off the existing /learn/ chapter pages ----
    anatomy_sec = None
    attached = st['attached'] or {}
    anat_meta = h.get('anatomy_chapters') or []
    if attached and anat_meta:
        anatomy_sec = {'slug': 'learn', 'label': 'Human Anatomy', 'id': 'human-anatomy'}
        by_key = {c['key']: c for c in anat_meta}
        for key, arts in attached.items():
            chap_meta = by_key.get(key)
            if not chap_meta:
                raise SystemExit(f'human-anatomy/{key}: no such atlas chapter')
            croute = f'/learn/{chap_meta["slug"]}/'
            chap_rec = {'slug': chap_meta['slug'], 'title': chap_meta['title'], 'route': croute,
                        'key': key, 'articles': arts, 'status': 'integrated', 'attached': True}
            for a in arts:
                af, aroute = a['front'], a['route']
                rel4 = relative_from(3)
                a_crumbs = [('Home', '/'), ('Study guides', '/learn/'), (chap_meta['title'], croute),
                            (af['h1'] if len(af['h1']) < 60 else af['title'], aroute)]
                a_html, a_toc, a_links = render_body(a['body'], rel4)
                if not a_links:
                    raise SystemExit(f'{aroute}: article needs at least one natural internal link')
                siblings = ''.join(f'<li><a href="../{E(o["front"]["slug"])}/">{E(o["front"]["h1"])}</a></li>'
                                   for o in arts if o is not a)
                more = (f'<section id="more" class="content-section"><div class="eyebrow">Continue the chapter</div>'
                        f'<h2>More in {E(chap_meta["title"])}</h2><ul class="more-list">{siblings}</ul>'
                        f'<p><a class="button alt" href="../">Back to the {E(chap_meta["title"])} study guide →</a></p></section>')
                objective = f'<div class="note objective"><strong>Learning objective.</strong> {E(af["objective"])}</div>'
                a_side = ('<aside class="sidebar" aria-label="On this page"><div class="side-card"><h2>In this article</h2>'
                          + ''.join(f'<a href="#{t_}">{E(hd)}</a>' for t_, hd in a_toc)
                          + ('<a href="#frequently-asked-questions">Frequently asked questions</a>' if af.get('faqs') else '') + '<a href="#sources">References</a><a href="#more">More in this chapter</a></div></aside>')
                a_hero = (f'<section class="shell hero article-hero"><div class="eyebrow">Human Anatomy · {E(chap_meta["title"])} · '
                          f'{max(3, round(a["words"] / 220))} min read</div><h1>{E(af["h1"])}</h1><p>{E(af["description"])}</p>'
                          f'<p class="byline">Corpus editorial reference · Updated {E(af["updated"])}</p></section>')
                a_main = f'<main id="content">{objective}{a_html}{faq_html(af)}{refs_html(a["srcs"], af["updated"], rel4)}{more}</main>'
                a_page = ('<div class="reading-track" aria-hidden="true"><span id="reading-progress"></span></div>'
                          + crumbs_html([(n, rel4(pth)) for n, pth in a_crumbs]) + a_hero
                          + f'<div class="shell article-grid">{a_main}{a_side}</div>')
                a_extra = ld([{'@context': 'https://schema.org', '@type': 'Article', 'headline': af['h1'],
                               'description': af['description'], 'datePublished': af['updated'],
                               'dateModified': af['updated'], 'url': url(aroute), 'wordCount': a['words'],
                               'author': {'@type': 'Organization', 'name': 'Corpus Anatomy Atlas'},
                               'publisher': {'@type': 'Organization', 'name': 'Corpus Anatomy Atlas'},
                               'isPartOf': {'@type': 'WebPage', 'url': url(croute)}}, crumb_ld(a_crumbs)] + faq_schema(af))
                html = document(af['title'], af['description'], aroute, a_page, depth=3, extra=a_extra)
                html = html.replace('<script defer src="../../../bot-loader.js?v=1"></script></body>',
                                    '<script defer src="../../../reading.js?v=33"></script><script defer src="../../../bot-loader.js?v=1"></script></body>')
                write(root / 'learn' / chap_meta['slug'] / af['slug'] / 'index.html', html)
                pages.append({'path': aroute, 'updated': af['updated']})
                all_articles.append({'section': anatomy_sec, 'chapter': chap_rec, 'article': a})

    # ---- central article library ----
    rel2 = relative_from(1)
    groups = []
    for sec in published_sections + ([anatomy_sec] if anatomy_sec else []):
        items = ''.join(
            f'<li class="lib-item" data-search="{E((x["article"]["front"]["h1"] + " " + x["chapter"]["title"] + " " + sec["label"] + " " + x["article"]["front"]["description"]).lower())}">'
            f'<a href="{E(rel2(x["article"]["route"]))}"><strong>{E(x["article"]["front"]["h1"])}</strong></a>'
            f'<small>{E(x["chapter"]["title"])} · {E(x["article"]["front"]["angle"])}</small><em>{E(x["article"]["front"]["description"])}</em></li>'
            for x in all_articles if x['section'] is sec)
        groups.append(f'<section class="content-section lib-group" id="lib-{E(sec["slug"])}"><h2><a href="{E(rel2("/" + sec["slug"] + "/"))}">{E(sec["label"])}</a></h2><ul class="lib-list">{items}</ul></section>')
    total = len(all_articles) + h['legacy_count']
    lib_body = (crumbs_html([('Home', rel2('/')), ('Article library', './')])
                + '<section class="shell hero"><div class="eyebrow">Article library</div><h1>Article Library: Every Corpus Study Article in One Place</h1>'
                + f'<p>Browse {total} original, source-linked study articles by section and chapter, or filter by topic.</p>'
                + '<div class="lib-filter"><label for="lib-q">Filter articles</label><input id="lib-q" type="search" autocomplete="off" placeholder="e.g. peptidoglycan, capsule, heart"><p id="lib-count" role="status" aria-live="polite"></p></div></section>'
                + '<main id="content" class="shell section-main">' + ''.join(groups)
                + f'<section class="content-section lib-group" id="lib-anatomy"><h2><a href="{rel2("/blog/")}">Human anatomy articles</a></h2><p class="section-lead">{h["legacy_count"]} long-form human anatomy articles are listed on the <a href="{rel2("/blog/")}">anatomy blog</a>, and the 74 illustrated chapters are in the <a href="{rel2("/learn/")}">study guides</a>.</p></section></main>'
                + f'<script defer src="{rel2("/library-filter.js")}?v=1"></script>')
    if published_sections:
        extra = ld([{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Corpus article library', 'url': url('/articles/')},
                    crumb_ld([('Home', '/'), ('Article library', '/articles/')])])
        write(root / 'articles' / 'index.html', document('Article Library: All Corpus Study Articles',
              'Browse every Corpus Anatomy Atlas study article by section and chapter: bacteriology, histology, virology, mycology and human anatomy guides.',
              '/articles/', lib_body, depth=1, extra=extra))
        pages.append({'path': '/articles/', 'updated': max(p['updated'] for p in pages)})

    out_dirs = [s['slug'] for s in published_sections] + (['articles'] if published_sections else [])
    return {'pages': pages, 'dirs': out_dirs, 'sections': sections, 'published_sections': published_sections,
            'articles': all_articles, 'attached': attached}


def nav_sections(root):
    """Sections with at least one complete chapter package, for the site header/footer."""
    out = []
    for p in sorted((root / 'content' / 'sections').glob('*.json')):
        sec = json.loads(p.read_text(encoding='utf-8'))
        sdir = root / 'content' / 'sections' / sec['id']
        if any((sdir / c['slug'] / 'diagram.svg').is_file() and len(list((sdir / c['slug'] / 'articles').glob('*.md'))) == 5
               for c in sec['chapters'] if (sdir / c['slug'] / 'articles').is_dir()):
            out.append((sec.get('order', 99), sec['label'], sec['slug']))
    return [(label, slug) for _, label, slug in sorted(out)]
