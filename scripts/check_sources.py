#!/usr/bin/env python3
"""Verify every article cites only sources that were pre-registered for its chapter.

The main build rejects a source id that is absent from content/sources.json, but it
cannot tell whether an id is *appropriate* to the chapter citing it. This checks each
anatomy article against the whitelist in content/anatomy-assignments.json, and checks
that sources.json itself has not grown entries without a recorded verification note.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build_sections as B  # noqa: E402

SOURCES = json.loads((ROOT / 'content' / 'sources.json').read_text(encoding='utf-8'))
ASSIGN = json.loads((ROOT / 'content' / 'anatomy-assignments.json').read_text(encoding='utf-8'))
SEC = ROOT / 'content' / 'sections'

problems = []

# 1. every registered source must carry a verification note and a real URL
for sid, s in SOURCES.items():
    if sid.startswith('_'):
        continue                                  # editorial note, not a source entry
    if not isinstance(s, dict):
        problems.append(f'sources.json: {sid} is not an object')
        continue
    if not s.get('url', '').startswith('https://'):
        problems.append(f'sources.json: {sid} has no https url')
    if not s.get('verified'):
        problems.append(f'sources.json: {sid} has no "verified" note recording how it was checked')
    if s.get('use') not in (None, 'cite', 'link-only'):
        problems.append(f'sources.json: {sid} has unexpected use {s.get("use")!r}')

# 2. anatomy articles may only cite their chapter's whitelist
checked = 0
for key, meta in ASSIGN.items():
    adir = SEC / 'human-anatomy' / key / 'articles'
    if not adir.is_dir():
        continue
    allowed = set(meta['allowed_source_ids'])
    for af in sorted(adir.glob('*.md')):
        front, _body = B.read_md(af)
        used = set(front.get('sources') or [])
        checked += 1
        outside = used - allowed
        if outside:
            problems.append(f'human-anatomy/{key}/{af.name}: cites {sorted(outside)} '
                            f'which are not in this chapter\'s allowed_source_ids')
        citable = [s for s in used if SOURCES.get(s, {}).get('use') == 'cite']
        if len(citable) < 2:
            problems.append(f'human-anatomy/{key}/{af.name}: only {len(citable)} citable source(s)')

# 3. section articles must cite ids that exist and are citable (whitelist is sources.json itself)
for af in sorted(SEC.glob('*/*/articles/*.md')):
    if af.parts[-4] == 'human-anatomy':
        continue
    front, _body = B.read_md(af)
    used = front.get('sources') or []
    checked += 1
    unknown = [s for s in used if s not in SOURCES]
    if unknown:
        problems.append(f'{af.relative_to(SEC)}: unknown source ids {unknown}')
    if sum(1 for s in used if SOURCES.get(s, {}).get('use') == 'cite') < 2:
        problems.append(f'{af.relative_to(SEC)}: fewer than two citable sources')

for p in problems:
    print(' -', p)
print(f'\nChecked {checked} articles against {len(SOURCES)} registered sources.')
if problems:
    print(f'SOURCE CHECK FAIL: {len(problems)} problem(s)')
    raise SystemExit(1)
print('SOURCE CHECK PASS: every article cites only pre-registered, chapter-appropriate sources.')
