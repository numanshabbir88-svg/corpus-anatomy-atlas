#!/usr/bin/env python3
"""Sync the SPA chapter FAQ with the curated seo/chapters JSON (single source of truth).

Why this exists
---------------
The interactive atlas reads its per-chapter FAQ (and SEO copy) from
HUMANIZED_CHAPTERS inside part-pins.js, while the static /learn/ study guides
are generated from seo/chapters/*.json. When the two drifted, the interactive
chapter pages and the study guides showed different questions — and one
malformed chapter entry could abort the HUMANIZED injection loop halfway,
silently removing the FAQ of every chapter listed after it ("some chapters
show the 5 Q&A, some show none").

What it does (idempotent, stdlib only, runs before build_seo.py):
1. For every seo/chapters/<key>.json, replaces the "questions" array of that
   chapter inside part-pins.js HUMANIZED_CHAPTERS with the curated five.
2. Wraps the injection loop body in a per-chapter try/catch so one bad entry
   can never blank the chapters after it.

The patched file is written back to the working tree, so build_seo.py copies
the synchronized version into site/ for publishing. Local builds therefore
also converge the checked-in file; Netlify build containers are ephemeral.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / 'part-pins.js'
SEO_DIR = ROOT / 'seo' / 'chapters'

HARDEN_MARKER = 'humanizeFailures'


def chapter_block_span(src: str, key: str):
    """Return (start, end) span of the {...} object for `key` at HUMANIZED depth."""
    m = re.search(r'"%s":\s*\{' % re.escape(key), src)
    if not m:
        return None
    start = m.end() - 1
    depth = 0
    for i in range(start, min(start + 500_000, len(src))):
        if src[i] == '{':
            depth += 1
        elif src[i] == '}':
            depth -= 1
            if depth == 0:
                return start, i
    return None


def sync_questions(src: str) -> tuple[str, int, int]:
    """Replace every chapter's questions array with the curated JSON copy."""
    synced = skipped = 0
    for path in sorted(SEO_DIR.glob('*.json')):
        key = path.stem
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            print(f'sync_spa_faq: invalid seo/chapters/{key}.json: {exc}', file=sys.stderr)
            continue
        questions = data.get('questions')
        if not isinstance(questions, list) or len(questions) != 5:
            print(f'sync_spa_faq: {key} does not carry five curated questions; left unchanged', file=sys.stderr)
            skipped += 1
            continue
        span = chapter_block_span(src, key)
        if span is None:
            print(f'sync_spa_faq: no HUMANIZED block for {key}; skipped', file=sys.stderr)
            skipped += 1
            continue
        start, end = span
        seg = src[start:end + 1]
        qi = seg.find('"questions":')
        if qi < 0:
            print(f'sync_spa_faq: {key} has no questions array; skipped', file=sys.stderr)
            skipped += 1
            continue
        ai = seg.find('[', qi)
        depth = 0
        ae = None
        for i in range(ai, len(seg)):
            if seg[i] == '[':
                depth += 1
            elif seg[i] == ']':
                depth -= 1
                if depth == 0:
                    ae = i
                    break
        if ae is None:
            print(f'sync_spa_faq: could not bracket questions array for {key}; skipped', file=sys.stderr)
            skipped += 1
            continue
        replacement = json.dumps(questions, ensure_ascii=False, separators=(',', ':'))
        if seg[ai:ae + 1] != replacement:
            src = src[:start] + seg[:ai] + replacement + seg[ae + 1:] + src[end + 1:]
            synced += 1
    return src, synced, skipped


OLD_LOOP = """for (const [k, d] of Object.entries(HUMANIZED_CHAPTERS)) {
  const o = ORGANS[k];
  if (!o) continue;
  o.seoSlug = d.seoSlug;
  o.blurb = d.blurb;
  o.seoTitle = d.seoTitle;
  o.seoDesc = d.seoDesc;
  o.seoKeywords = d.seoKeywords;
  o.h1 = d.h1;
  o.lead = d.lead;
  o.overview = d.overview;
  o.questions = d.questions;
  if (Array.isArray(d.overview) && d.overview.length) {
    o.summary = d.overview[0];
  }
}"""

NEW_LOOP = """/* One malformed chapter entry must never abort the whole loop: a mid-loop
   throw silently removed the FAQ (and SEO copy) of every chapter listed after
   the failing key, which is exactly the "some chapters show Q/A, some don't"
   bug. Each chapter is applied independently and failures are counted. */
let humanizeFailures = 0;
for (const [k, d] of Object.entries(HUMANIZED_CHAPTERS)) {
  try {
    const o = ORGANS[k];
    if (!o) continue;
    if (typeof d.seoSlug === 'string') o.seoSlug = d.seoSlug;
    if (typeof d.blurb === 'string') o.blurb = d.blurb;
    if (typeof d.seoTitle === 'string') o.seoTitle = d.seoTitle;
    if (typeof d.seoDesc === 'string') o.seoDesc = d.seoDesc;
    if (typeof d.seoKeywords === 'string') o.seoKeywords = d.seoKeywords;
    if (typeof d.h1 === 'string') o.h1 = d.h1;
    if (typeof d.lead === 'string') o.lead = d.lead;
    if (Array.isArray(d.overview) && d.overview.length) {
      o.overview = d.overview;
      o.summary = d.overview[0];
    }
    if (Array.isArray(d.questions) && d.questions.length) {
      o.questions = d.questions;
    }
  } catch (err) {
    humanizeFailures++;
    if (window.console && console.warn) console.warn('part-pins: chapter ' + k + ' skipped humanized copy:', err);
  }
}
if (window.CORPUS_PIN_REPORT) window.CORPUS_PIN_REPORT.humanized = Object.keys(HUMANIZED_CHAPTERS).length - humanizeFailures;"""


def harden_loop(src: str) -> tuple[str, bool]:
    if HARDEN_MARKER in src:
        return src, True
    if OLD_LOOP not in src:
        print('sync_spa_faq: WARNING - HUMANIZED injection loop not found in expected shape; '
              'left unhardened (deploy continues with the current loop)', file=sys.stderr)
        return src, False
    return src.replace(OLD_LOOP, NEW_LOOP), True


def main() -> int:
    if not PINS.exists():
        print(f'sync_spa_faq: {PINS} not found', file=sys.stderr)
        return 0
    src = PINS.read_text(encoding='utf-8')
    src, synced, skipped = sync_questions(src)
    src, hardened = harden_loop(src)
    if src != PINS.read_text(encoding='utf-8'):
        PINS.write_text(src, encoding='utf-8')
    print(f'sync_spa_faq: questions synced for {synced} chapter(s), '
          f'{skipped} skipped, injection loop {"hardened" if hardened else "NOT hardened"}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
