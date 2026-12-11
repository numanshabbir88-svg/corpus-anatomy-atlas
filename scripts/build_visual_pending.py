"""Generate content/visual-pending.json: the visual work deferred to the image phase.

Content completion and visual completion are tracked separately. This script records, for
every published chapter, which visuals exist today and what a realistic 3D render would need
to show, so the next (image-only) session can work from a precise brief without re-reading
the content. It never claims an image exists: entries are generated from files on disk.
"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROV = json.loads((ROOT / 'content' / 'visual-provenance.json').read_text()) if (ROOT / 'content' / 'visual-provenance.json').exists() else {}


def front(md: Path):
    m = re.match(r'^---\n(.*?)\n---\n', md.read_text(encoding='utf-8'), re.S)
    return json.loads(m.group(1)) if m else {}


def main():
    out = {
        'generated': date.today().isoformat(),
        'note': ('Diagrams and illustrations are tracked separately from scientific review. '
                 'Generated conceptual illustrations are not micrographs and need expert review. '
                 'See VISUALS.md and content/visual-provenance.json.'),
        'chapters': [],
    }
    for sp in sorted((ROOT / 'content' / 'sections').glob('*.json'),
                     key=lambda p: json.loads(p.read_text())['order']):
        sec = json.loads(sp.read_text(encoding='utf-8'))
        sdir = ROOT / 'content' / 'sections' / sec['id']
        for ch in sec['chapters']:
            cdir = sdir / ch['slug']
            if not (cdir / 'chapter.md').is_file():
                continue
            f = front(cdir / 'chapter.md')
            have = []
            if (cdir / 'diagram.svg').is_file():
                have.append({'type': 'svg_diagram', 'file': str((cdir / 'diagram.svg').relative_to(ROOT)),
                             'shown_on_chapter': f.get('visual_layout') != 'interactive'})
            for r in f.get('renders', []):
                have.append({'type': '3d_render', 'image': r['image'],
                             'method': PROV.get(r['image'], {}).get('method', 'unknown'),
                             'ai_generated': PROV.get(r['image'], {}).get('ai_generated')})
            out['chapters'].append({
                'id': f'{sec["id"]}/{ch["slug"]}',
                'route': f'/{sec["slug"]}/{ch["slug"]}/',
                'title': ch['title'],
                'visual_layout': f.get('visual_layout', 'diagram'),
                'have': have,
                'wants_3d_render': {
                    'status': 'illustration_present_review_pending' if any(h['type'] == '3d_render' for h in have) else 'pending',
                    'must_show': [s['name'] for s in f.get('structures', [])],
                    'caption_must_state': 'original render, not a micrograph; not to scale',
                    'style_reference': 'img/webp/heart.webp (existing site plates: realistic 3D, glossy, neutral background)',
                    'publish_as': 'img/{webp,medium,thumb}/<name>.webp at 1200/1024/480 px wide',
                    'wire_up': 'add a "renders" entry to the chapter front matter; build_sections.py emits the figure',
                },
            })
    (ROOT / 'content' / 'visual-pending.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    pend = sum(1 for c in out['chapters'] if not any(h['type'] == '3d_render' for h in c['have']))
    print(f'Visual-pending: {len(out["chapters"])} published chapters, '
          f'{len(out["chapters"]) - pend} with a 3D render, {pend} awaiting one; '
          f'{sum(c["visual_layout"] == "interactive" for c in out["chapters"])} interactive visual guides.')


if __name__ == '__main__':
    main()
