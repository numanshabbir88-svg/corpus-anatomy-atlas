"""Audit curated article FAQs against both rendered text and JSON-LD.

Articles not yet curated are reported, not silently filled with generic questions.
Preview builds deliberately carry no JSON-LD; production must match visible answers.
This is a structural audit, not medical approval or a promise of search rich results.
"""
import json
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from build_context import site_origin

ROOT = Path(__file__).resolve().parent.parent

class FAQPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_faq = False
        self.capture = None
        self.buf = []
        self.questions, self.answers, self.schemas = [], [], []
        self.script = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'section' and a.get('id') == 'frequently-asked-questions':
            self.in_faq = True
        if self.in_faq and tag in ('dt', 'dd'):
            self.capture, self.buf = tag, []
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.script = []

    def handle_data(self, data):
        if self.capture:
            self.buf.append(data)
        if self.script is not None:
            self.script.append(data)

    def handle_endtag(self, tag):
        if tag == self.capture:
            value = ''.join(self.buf).strip()
            (self.questions if tag == 'dt' else self.answers).append(value)
            self.capture, self.buf = None, []
        if self.in_faq and tag == 'section':
            self.in_faq = False
        if tag == 'script' and self.script is not None:
            data = json.loads(''.join(self.script))
            self.schemas.extend(data if isinstance(data, list) else [data])
            self.script = None


def main():
    manifest = json.loads((ROOT / 'content' / 'manifest.json').read_text(encoding='utf-8'))
    by_source = {a.get('source_file'): a.get('route') for s in manifest['sections']
                 for c in s['chapters'] for a in c.get('articles', []) if a.get('source_file')}
    files = sorted((ROOT / 'content' / 'sections').glob('*/*/articles/*.md'))
    counts = Counter()
    for path in files:
        front = json.loads(path.read_text(encoding='utf-8').split('\n---\n', 1)[0][4:])
        faqs = front.get('faqs')
        if faqs is None:
            counts['pending'] += 1
            continue
        counts['complete'] += 1
        source = str(path.relative_to(ROOT))
        route = by_source.get(source)
        if not route:
            raise SystemExit(f'{source}: curated FAQ has no published article route')
        html_file = ROOT / 'site' / route.lstrip('/') / 'index.html'
        if not html_file.is_file():
            raise SystemExit(f'{source}: rendered article missing')
        page = FAQPage()
        page.feed(html_file.read_text(encoding='utf-8'))
        expected_q = [item['question'] for item in faqs]
        expected_a = [item['answer'] for item in faqs]
        if len(faqs) != 5 or page.questions != expected_q or page.answers != expected_a:
            raise SystemExit(f'{source}: rendered FAQs do not match five source questions and answers')
        schema = [s for s in page.schemas if isinstance(s, dict) and s.get('@type') == 'FAQPage']
        if site_origin():
            if len(schema) != 1:
                raise SystemExit(f'{source}: production needs one FAQPage schema')
            articles = [s for s in page.schemas if isinstance(s, dict) and s.get('@type') == 'Article']
            expected_images = [r['image'] for r in front.get('article_renders', [])] + front.get('visuals', [])
            if len(articles) != 1:
                raise SystemExit(f'{source}: production needs one Article schema')
            if expected_images:
                urls = [site_origin() + '/img/webp/' + image + '.webp' for image in expected_images]
                if articles[0].get('image') != urls:
                    raise SystemExit(f'{source}: Article image schema differs from visible illustrations')
                for image in expected_images:
                    if not (ROOT / 'site' / 'img' / 'webp' / (image + '.webp')).is_file():
                        raise SystemExit(f'{source}: Article schema image file missing: {image}')
            entities = schema[0].get('mainEntity', [])
            if ([q.get('name') for q in entities] != expected_q or
                [q.get('acceptedAnswer', {}).get('text') for q in entities] != expected_a):
                raise SystemExit(f'{source}: FAQ schema differs from visible questions or answers')
        elif schema:
            raise SystemExit(f'{source}: preview unexpectedly contains FAQPage schema')
    print(f'Article FAQ audit PASS: {counts["complete"]} of {len(files)} articles have five curated FAQs; '
          f'{counts["pending"]} still pending. Structural checks do not establish medical accuracy.')

if __name__ == '__main__':
    main()
