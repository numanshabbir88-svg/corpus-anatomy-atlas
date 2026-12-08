#!/usr/bin/env python3
"""Validate every content file independently and report all problems at once.

The main build stops at the first defect, which is right for publishing but poor
for parallel authoring. This reports the full list, and exits non-zero only if a
chapter that is *complete* (five articles) has a defect, so work in progress on a
chapter that is still being written does not look like a failure.

Usage:  python3 scripts/check_content.py [path-fragment ...]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build_sections as B  # noqa: E402

SOURCES = json.loads((ROOT / 'content' / 'sources.json').read_text(encoding='utf-8'))
SEC = ROOT / 'content' / 'sections'


def meta_problems(front, body, is_chapter):
    out = []
    title = front.get('title', '')
    full = title if len(title) == 55 else f'{title} | Corpus'
    if not 30 <= len(full) <= 70:
        out.append(f'title+suffix {len(full)} chars (need 30-70)')
    desc = front.get('description', '')
    if not 120 <= len(desc) <= 160:
        out.append(f'description {len(desc)} chars (need 120-160)')
    n = B.words(body)
    floor = B.MIN_CHAPTER_WORDS if is_chapter else B.MIN_ARTICLE_WORDS
    if n < floor:
        out.append(f'{n} words (need {floor})')
    if not is_chapter:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', front.get('slug', '')):
            out.append(f'bad slug {front.get("slug")!r}')
        if body.count('\n## ') + body.startswith('## ') < 3:
            out.append('fewer than three H2 sections')
    ids = front.get('sources') or []
    unknown = [s for s in ids if s not in SOURCES]
    if unknown:
        out.append(f'unknown source ids {unknown}')
    citable = sum(1 for s in ids if s in SOURCES and SOURCES[s].get('use') == 'cite')
    if citable < 2:
        out.append(f'{citable} citable sources (need 2)')
    return out, n


def site_wide_index():
    """Titles, descriptions and long paragraphs from every file on the site.

    Uniqueness is a site-wide constraint, so a filtered run still has to compare
    against everything, or it reports clean while colliding with another chapter.
    """
    titles, descs, paras = {}, {}, {}
    files = sorted(SEC.glob('*/*/articles/*.md')) + sorted(SEC.glob('*/*/chapter.md'))
    for f in files:
        try:
            front, body = B.read_md(f)
        except Exception:
            continue
        where = f.relative_to(SEC).as_posix()
        full = front.get('title', '')
        full = full if len(full) == 55 else f'{full} | Corpus'
        titles.setdefault(full, []).append(where)
        descs.setdefault(front.get('description', ''), []).append(where)
        for para in re.split(r'\n\s*\n', body):
            para = ' '.join(para.split())
            if len(para) > 120 and not para.startswith(('#', '- ', '| ')):
                paras.setdefault(para, []).append(where)
    # the chapter pages of the atlas share the same title and description namespace
    for cf in sorted((ROOT / 'seo' / 'chapters').glob('*.json')):
        c = json.loads(cf.read_text(encoding='utf-8'))
        titles.setdefault(c.get('title', ''), []).append(f'seo/chapters/{cf.name}')
        descs.setdefault(c.get('description', ''), []).append(f'seo/chapters/{cf.name}')
    return titles, descs, paras


def main(filters):
    titles, descs, problems, chapters = {}, {}, [], []
    site_titles, site_descs, site_paras = site_wide_index()
    for store, label in ((site_titles, 'title'), (site_descs, 'description'), (site_paras, 'paragraph')):
        for value, wheres in store.items():
            if len(wheres) > 1:
                problems.append((wheres[0], '(site-wide)',
                                 [f'{label} also used by {", ".join(wheres[1:])}']))
    for chap_dir in sorted(p for p in SEC.glob('*/*') if p.is_dir()):
        rel = chap_dir.relative_to(SEC).as_posix()
        if filters and not any(f in rel for f in filters):
            continue
        attached = chap_dir.parent.name == 'human-anatomy'
        files = []
        if not attached:
            files.append((chap_dir / 'chapter.md', True))
        files += [(f, False) for f in sorted((chap_dir / 'articles').glob('*.md'))]
        arts = sum(1 for f, isc in files if not isc)
        missing = []
        if not attached:
            if not (chap_dir / 'chapter.md').is_file():
                missing.append('chapter.md')
            if not (chap_dir / 'diagram.svg').is_file():
                missing.append('diagram.svg')
        if arts != 5:
            missing.append(f'{arts}/5 articles')
        words_total = 0
        for f, is_chapter in files:
            if not f.is_file():
                continue
            try:
                front, body = B.read_md(f)
            except Exception as exc:                      # malformed front matter
                problems.append((rel, f.name, [f'unreadable: {exc}']))
                continue
            probs, n = meta_problems(front, body, is_chapter)
            words_total += n
            full = front.get('title', '')
            full = full if len(full) == 55 else f'{full} | Corpus'
            if full in titles:
                probs.append(f'title duplicates {titles[full]}')
            else:
                titles[full] = f'{rel}/{f.name}'
            d = front.get('description', '')
            if d in descs:
                probs.append(f'description duplicates {descs[d]}')
            else:
                descs[d] = f'{rel}/{f.name}'
            if probs:
                problems.append((rel, f.name, probs))
        chapters.append((rel, arts, missing, words_total))

    blocking = 0
    for rel, name, probs in problems:
        if name == '(site-wide)':
            blocking += 1
            print(f'[BLOCKING] {rel}: ' + '; '.join(probs))
            continue
        complete = next((c for c in chapters if c[0] == rel and not c[2]), None)
        tag = 'BLOCKING' if complete else 'in progress'
        if complete:
            blocking += 1
        print(f'[{tag}] {rel}/{name}: ' + '; '.join(probs))

    ready = [c for c in chapters if not c[2]]
    partial = [c for c in chapters if c[2]]
    print(f'\n{len(ready)} complete chapter packages, {len(partial)} incomplete, '
          f'{sum(c[1] for c in chapters)} article files, '
          f'{sum(c[3] for c in chapters):,} words of content')
    for rel, arts, missing, _w in partial:
        print(f'  incomplete: {rel} — missing {", ".join(missing)}')
    if blocking:
        print(f'\n{blocking} defect(s) in complete packages will fail the build.')
        return 1
    print('\nNo defects in any complete package.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
