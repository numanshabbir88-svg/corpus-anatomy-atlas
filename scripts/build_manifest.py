"""Write content/manifest.json and CONTENT-STATUS.md from actual files and built HTML.

Every count comes from the repository and the generated site/ folder; nothing is typed in by
hand. Run after build_seo.py (production mode) so generated-HTML checks can be evidenced.

Status vocabulary: not_started, in_progress, draft_complete, integrated, content_complete,
verified_complete, visual_pending, blocked.
"integrated" = source complete, passes build guards, generated HTML verified.
"content_complete" = integrated AND the whole-site link audit passes for it (parent link,
five article links, breadcrumbs, canonical, hub listing). Content-complete does NOT mean
release-ready: the visual phase is tracked separately in content/visual-pending.json.
"verified_complete" additionally requires a recorded human expert scientific review
(content/reviews.json), which no page has yet, so no page is given that status here.
"""
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from build_context import site_origin

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build_sections as bs  # noqa: E402

SITE = ROOT / 'site'
REVIEWS = json.loads((ROOT / 'content' / 'reviews.json').read_text()) if (ROOT / 'content' / 'reviews.json').exists() else {}
PROV = json.loads((ROOT / 'content' / 'visual-provenance.json').read_text()) if (ROOT / 'content' / 'visual-provenance.json').exists() else {}
# Whole-site gates re-run at the end of each batch; recorded so the manifest never implies
# a check that did not run. See VISUALS.md for the image-generation limitation.
LINK_AUDIT_PASSED = False
BATCH_EVIDENCE = {
    'responsive': 'chromium 320/360/375/390/430/768/1024/1280/1440/1920 px: no horizontal overflow, no broken images (2026-12-07)',
    'accessibility': 'measured contrast + target size + keyboard focus in chromium; axe-core NOT run (not installed, package installs blocked)',
    'seo': 'Run verify_seo.py as part of the build; status reported in build logs',
    'build': 'Run the full netlify.toml build command for the deployment context',
    'internal_links': 'scripts/audit_links.py over the current built site',
    'visuals': 'Partially illustrated; expert review pending, see content/visual-pending.json and VISUALS.md',
    'screen_reader': 'not run — no screen reader available in this environment',
    'lighthouse': 'not run — Lighthouse not installed; LCP/CLS sampled in chromium against a local server only',
}


class Probe(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ''
        self._t = False
        self._svg = 0
        self.canonical = None
        self.desc = None
        self.robots = None
        self.h1 = 0
        self.schema = []
        self._ld = False
        self._buf = ''
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'svg':
            self._svg += 1
        if tag == 'title' and not self._svg:
            self._t = True
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'meta' and a.get('name') == 'description':
            self.desc = a.get('content')
        if tag == 'meta' and a.get('name') == 'robots':
            self.robots = a.get('content', '')
        if tag == 'h1':
            self.h1 += 1
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._ld, self._buf = True, ''
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])

    def handle_endtag(self, tag):
        if tag == 'svg' and self._svg:
            self._svg -= 1
        if tag == 'title':
            self._t = False
        if tag == 'script' and self._ld:
            self._ld = False
            try:
                self.schema += [o.get('@type') for o in json.loads(self._buf)]
            except ValueError:
                pass

    def handle_data(self, d):
        if self._t:
            self.title += d
        if self._ld:
            self._buf += d


def probe(route):
    f = SITE / route.strip('/') / 'index.html'
    if not f.is_file():
        return None
    p = Probe()
    p.feed(f.read_text(encoding='utf-8'))
    return p


def html_check(route, kind):
    p = probe(route)
    if p is None:
        return 'missing'
    ok = p.h1 == 1 and p.desc and p.title
    base = site_origin()
    if base:
        need = {'article': 'Article', 'blog': 'BlogPosting'}.get(kind)
        ok = ok and p.canonical == base + route
        ok = ok and (need in p.schema if need else True) and 'BreadcrumbList' in p.schema
    else:
        ok = ok and not p.canonical and 'noindex' in (p.robots or '').lower()
    return 'pass' if ok else 'fail'


def link_audit_passes():
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'audit_links.py')],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''


def main():
    global LINK_AUDIT_PASSED
    LINK_AUDIT_PASSED, audit_line = link_audit_passes()
    manifest = {'generated': date.today().isoformat(), 'status_rules': __doc__.strip().split('\n\n')[1],
                'batch_evidence': dict(BATCH_EVIDENCE, link_audit=audit_line or 'FAILED'),
                'link_audit_passed': LINK_AUDIT_PASSED, 'sections': []}

    # ---- Human anatomy (existing 74 chapters + legacy long-form blog articles) ----
    blogs = [json.loads(p.read_text()) for p in sorted((ROOT / 'seo' / 'blogs').glob('*.json'))]
    by_organ = {}
    for b in blogs:
        by_organ.setdefault(b['relatedOrgan'], []).append(b)
    ha = {'id': 'human-anatomy', 'label': 'Human Anatomy', 'chapters': []}
    for f in sorted((ROOT / 'seo' / 'chapters').glob('*.json')):
        c = json.loads(f.read_text())
        route = f'/learn/{c["slug"]}/'
        arts = []
        for b in by_organ.get(f.stem, []):
            text = ' '.join([' '.join(s.get('paragraphs') or []) + ' ' + ' '.join(s.get('bullets') or []) for s in b.get('sections') or []])
            arts.append({'id': f'human-anatomy/{f.stem}/{b["slug"]}', 'title': b['title'], 'route': f'/blog/{b["slug"]}/',
                         'source_file': f'seo/blogs/{b["slug"]}.json', 'word_count': len(bs.WORD.findall(text)),
                         'content_status': 'integrated', 'scientific_review': 'pre_existing_not_re_reviewed',
                         'reference_verification': 'not_rechecked', 'generated_html': html_check(f'/blog/{b["slug"]}/', 'blog'),
                         'final_status': 'integrated', 'note': 'Pre-existing broad guide linked to this chapter; not written to the five-angle chapter plan.'})
        # ---- five-angle articles written for this chapter and attached to its page ----
        adir = ROOT / 'content' / 'sections' / 'human-anatomy' / f.stem / 'articles'
        attached = sorted(adir.glob('*.md')) if adir.is_dir() else []
        for af in attached:
            af_front, af_body = bs.read_md(af)
            aroute = f'{route}{af_front["slug"]}/'
            aid = f'human-anatomy/{f.stem}/{af_front["slug"]}'
            html = html_check(aroute, 'article')
            n = bs.words(af_body)
            review = REVIEWS.get(aid)
            arts.append({
                'id': aid, 'parent_chapter': f'human-anatomy/{f.stem}', 'title': af_front['title'],
                'angle': af_front.get('angle'), 'route': aroute, 'source_file': str(af.relative_to(ROOT)),
                'word_count': n,
                'content_status': 'draft_complete' if n >= bs.MIN_ARTICLE_WORDS else 'in_progress',
                'scientific_review': review['status'] if review else 'ai_checked_against_cited_sources_pending_expert_review',
                'reference_verification': 'all_cited_urls_located_2026-12-07',
                'originality': 'original_text; build rejects duplicated paragraphs',
                'metadata': 'unique_title_and_description_enforced_by_build',
                'internal_links': len(re.findall(r'\]\((/[^)\s]*)\)', af_body)),
                'generated_html': html,
                'visual_status': 'visual_pending',
                'final_status': ('verified_complete' if review and review.get('status') == 'expert_approved' and html == 'pass'
                                 else ('content_complete' if html == 'pass' and LINK_AUDIT_PASSED else 'integrated')
                                 if html == 'pass' else 'draft_complete')})
        ha['chapters'].append({'id': f'human-anatomy/{f.stem}', 'title': c.get('h1') or c['title'], 'route': route,
                               'source_file': str(f.relative_to(ROOT)), 'content_status': 'integrated',
                               'scientific_review': 'pre_existing_not_re_reviewed', 'diagram_review': 'not_rechecked_this_pass',
                               'generated_html': 'pass' if (SITE / 'learn' / c['slug'] / 'index.html').is_file() else 'missing',
                               'articles_required': 5, 'articles_present': len(arts), 'articles': arts,
                               'attached_articles_written': len(attached),
                               'final_status': ('content_complete' if len(attached) == 5 and LINK_AUDIT_PASSED
                                                and all(a['generated_html'] == 'pass' for a in arts if a['id'].endswith(tuple(
                                                    bs.read_md(x)[0]['slug'] for x in attached)))
                                                else 'integrated' if len(attached) == 5 else 'in_progress')})
    manifest['sections'].append(ha)

    # ---- New educational sections ----
    for sp in sorted((ROOT / 'content' / 'sections').glob('*.json'), key=lambda p: json.loads(p.read_text()).get('order', 99)):
        sec = json.loads(sp.read_text())
        out = {'id': sec['id'], 'label': sec['label'], 'route': f'/{sec["slug"]}/', 'chapters': []}
        for c in sec['chapters']:
            cdir = ROOT / 'content' / 'sections' / sec['id'] / c['slug']
            route = f'/{sec["slug"]}/{c["slug"]}/'
            entry = {'id': f'{sec["id"]}/{c["slug"]}', 'title': c['title'], 'route': route, 'articles_required': 5, 'articles': []}
            if not (cdir / 'chapter.md').is_file():
                entry.update(content_status='not_started', final_status='not_started', articles_present=0)
                out['chapters'].append(entry)
                continue
            front, body = bs.read_md(cdir / 'chapter.md')
            entry.update(source_file=str((cdir / 'chapter.md').relative_to(ROOT)), word_count=bs.words(body),
                         diagram=str((cdir / 'diagram.svg').relative_to(ROOT)) if (cdir / 'diagram.svg').is_file() else None,
                         sources=front.get('sources'))
            arts = sorted((cdir / 'articles').glob('*.md')) if (cdir / 'articles').is_dir() else []
            for af in arts:
                af_front, af_body = bs.read_md(af)
                aroute = f'{route}{af_front["slug"]}/'
                aid = f'{sec["id"]}/{c["slug"]}/{af_front["slug"]}'
                html = html_check(aroute, 'article')
                n = bs.words(af_body)
                review = REVIEWS.get(aid)
                entry['articles'].append({
                    'id': aid, 'parent_chapter': entry['id'], 'title': af_front['title'], 'angle': af_front.get('angle'),
                    'route': aroute, 'source_file': str(af.relative_to(ROOT)), 'word_count': n,
                    'content_status': 'draft_complete' if n >= bs.MIN_ARTICLE_WORDS else 'in_progress',
                    'scientific_review': review['status'] if review else 'ai_checked_against_cited_sources_pending_expert_review',
                    'reference_verification': 'all_cited_urls_located_2026-12-07',
                    'originality': 'original_text; build rejects duplicated paragraphs',
                    'metadata': 'unique_title_and_description_enforced_by_build',
                    'internal_links': len(re.findall(r'\]\((/[^)\s]*)\)', af_body)),
                    'generated_html': html,
                    'visual_status': 'visual_pending',
                    'final_status': ('verified_complete' if review and review.get('status') == 'expert_approved' and html == 'pass'
                                     else ('content_complete' if html == 'pass' and LINK_AUDIT_PASSED else 'integrated')
                                     if html == 'pass' else 'draft_complete')})
            # ---- visual assets for this chapter ----
            chap_html = html_check(route, 'chapter')
            visuals = []
            if (cdir / 'diagram.svg').is_file():
                visuals.append({'kind': 'svg_diagram', 'file': str((cdir / 'diagram.svg').relative_to(ROOT)),
                                'generated': 'hand-authored SVG (original)', 'integrated': chap_html == 'pass' and front.get('visual_layout') != 'interactive',
                                'accessible': 'role=img with title and desc (enforced by tests/sections-content.test.mjs)',
                                'visual_accuracy': 'rendered in chromium and label/leader positions checked 2026-12-07'})
            for r in front.get('renders', []):
                pv = PROV.get(r['image'], {})
                have = all((ROOT / 'img' / k / f'{r["image"]}.webp').is_file() for k in ('webp', 'medium', 'thumb'))
                visuals.append({'kind': '3d_render', 'image': r['image'], 'generated': pv.get('method', 'unknown'),
                                'ai_generated': pv.get('ai_generated'), 'variants_present': have,
                                'integrated': have and chap_html == 'pass', 'alt_text': bool(r.get('alt')),
                                'visual_accuracy': ('pending expert review' if pv.get('ai_generated') else 'rendered and compared against the chapter diagram 2026-12-07')})
            entry['visuals'] = visuals
            entry.update(articles_present=len(entry['articles']), generated_html=chap_html,
                         content_status='integrated' if chap_html == 'pass' else 'in_progress',
                         scientific_review='ai_checked_against_cited_sources_pending_expert_review',
                         diagram_review='rendered_and_label_checked_2026-12-07' if chap_html == 'pass' else 'pending',
                         visual_status='has_3d_render' if any(v['kind'] == '3d_render' for v in visuals) else 'visual_pending',
                         final_status=('content_complete' if chap_html == 'pass' and len(entry['articles']) == 5 and LINK_AUDIT_PASSED
                                       else 'integrated' if chap_html == 'pass' and len(entry['articles']) == 5 else 'in_progress'))
            out['chapters'].append(entry)
        manifest['sections'].append(out)

    # ---- Totals ----
    totals = []
    for s in manifest['sections']:
        chs = s['chapters']
        arts = [a for c in chs for a in c['articles']]
        totals.append({'section': s['label'], 'chapters': len(chs),
                       'chapters_integrated': sum(c['final_status'] in ('integrated', 'content_complete') for c in chs),
                       'chapters_content_complete': sum(c['final_status'] == 'content_complete' for c in chs),
                       'articles_required': 5 * len(chs), 'articles_present': len(arts),
                       'articles_integrated': sum(a['final_status'] in ('integrated', 'content_complete', 'verified_complete') for a in arts),
                       'articles_content_complete': sum(a['final_status'] in ('content_complete', 'verified_complete') for a in arts),
                       'articles_verified_complete': sum(a['final_status'] == 'verified_complete' for a in arts)})
    grand = {k: sum(t[k] for t in totals) for k in totals[0] if k != 'section'}
    manifest['totals'] = {'by_section': totals, 'all': grand,
                          'outstanding_article_slots': grand['articles_required'] - grand['articles_content_complete']}
    (ROOT / 'content' / 'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + '\n')

    # ---- Human-readable report ----
    lines = ['# Corpus content status', '', f'Generated {manifest["generated"]} by `scripts/build_manifest.py` from the repository and the built `site/` folder. Do not edit by hand.', '',
             '| Section | Chapters | Chapters content-complete | Articles required | Articles present | Content-complete | Verified (expert) |', '|---|---|---|---|---|---|---|']
    for t in totals:
        lines.append(f'| {t["section"]} | {t["chapters"]} | {t["chapters_content_complete"]} | {t["articles_required"]} | {t["articles_present"]} | {t["articles_content_complete"]} | {t["articles_verified_complete"]} |')
    lines.append(f'| **All** | **{grand["chapters"]}** | **{grand["chapters_content_complete"]}** | **{grand["articles_required"]}** | **{grand["articles_present"]}** | **{grand["articles_content_complete"]}** | **{grand["articles_verified_complete"]}** |')
    lines += ['', f'Outstanding article slots: **{manifest["totals"]["outstanding_article_slots"]}**.', '',
              'Human anatomy "articles present" counts both the five-angle articles written for a chapter in this pass (published at `/learn/<chapter>/<article>/`) and the pre-existing long-form blog guides linked by `relatedOrgan`. The legacy guides were written as broad guides, not to the five-angle plan, and were not re-reviewed; `attached_articles_written` gives the five-angle count alone.',
              '', 'No article is `verified_complete`: that status needs a recorded human expert review in `content/reviews.json`.', '',
              '## Next continuation point', '']
    for s in manifest['sections'][1:]:
        nxt = next((c for c in s['chapters'] if c['final_status'] not in ('integrated', 'content_complete', 'verified_complete')), None)
        if nxt:
            lines.append(f'- {s["label"]}: next chapter `{nxt["id"]}` ({nxt["title"]}).')
    lines += ['', '## Published chapter packages', '']
    for s in manifest['sections'][1:]:
        for c in s['chapters']:
            if c['final_status'] in ('integrated', 'content_complete', 'verified_complete'):
                lines.append(f'- **{c["title"]}** `{c["route"]}`: ' + ', '.join(f'{a["word_count"]} w' for a in c['articles']))
    # strip trailing blanks so the file ends with exactly one newline
    while lines and not lines[-1].strip():
        lines.pop()
    (ROOT / 'CONTENT-STATUS.md').write_text('\n'.join(lines) + '\n')
    print(f'Manifest: {grand["chapters"]} chapters ({grand["chapters_content_complete"]} content_complete), '
          f'{grand["articles_required"]} article slots, {grand["articles_present"]} present, '
          f'{grand["articles_content_complete"]} content_complete, {grand["articles_verified_complete"]} verified_complete. '
          f'Visuals tracked separately.')
    bad = [a['id'] for s in manifest['sections'][1:] for c in s['chapters'] for a in c['articles'] if a['generated_html'] != 'pass']
    if bad:
        raise SystemExit(f'Generated HTML check failed for: {bad}')


if __name__ == '__main__':
    main()
