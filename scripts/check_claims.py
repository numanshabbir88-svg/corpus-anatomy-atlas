#!/usr/bin/env python3
"""Flag the claim types most likely to have been invented.

check_sources.py proves that every cited source id is registered and appropriate to
its chapter. It cannot prove that a sentence matches what that source says, and an
earlier batch did ship drug-mechanism claims that no registered source supported.

This checks the two patterns where that failure actually occurred:

  1. Named therapeutic agents and named enzymes. Each one listed in ALLOWED below was
     checked against a registered source and the supporting source is recorded with it.
     A named agent that is not in that list fails, so adding one is a deliberate act
     that requires finding a source first.

  2. Bare quantitative claims. A figure stated without naming where it comes from is
     the signature of an invented statistic, so a percentage or an "N to M" range has
     to be attributed in the same sentence.

Neither check can confirm that prose is faithful to a source. They narrow the places a
human reviewer has to look, and they stop the specific regression that happened before.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEC = ROOT / 'content' / 'sections'

# Named agents and enzymes that a registered source demonstrably supports.
# value = the source id that supports it, and what that source states.
#
# Every entry below was checked by opening the named source and confirming it states
# what is claimed. Agents that no registered source named were removed from the content
# and replaced by their class and mechanism, rather than being allowlisted on trust:
# daptomycin, chlorhexidine, chloramphenicol, fosfomycin, D-cycloserine, lysostaphin,
# colistin, aciclovir, co-trimoxazole, and the individual azole and echinocandin members.
ALLOWED = {
    'methicillin': 'silhavy-envelope: MRSA strains express PBP2A, a transpeptidase that '
                   'couples only pentaglycine-branched peptide substrates',
    'polymyxin b': 'sun-outer-membrane: a cationic cyclic lipopeptide that binds LPS '
                   'stoichiometrically',
    'amphotericin b': 'mcginnis-mycology: polyenes bind ergosterol, causing leakage',
    'polyene': 'mcginnis-mycology: binds ergosterol in the plasma membrane',
    'imidazole': 'mcginnis-mycology: interferes with 14-alpha-demethylase',
    'triazole': 'mcginnis-mycology: interferes with 14-alpha-demethylase',
    'azole': 'mcginnis-mycology: imidazoles and triazoles block ergosterol formation',
    'griseofulvin': 'mcginnis-mycology: binds microtubule-associated proteins',
    '14-alpha-demethylase': 'mcginnis-mycology: cytochrome P450-dependent, azole target',
    'echinocandin': 'gow-fungal-wall: inhibits beta-(1,3) glucan synthesis',
    'glucan synthase': 'gow-fungal-wall: Fks1 beta-(1,3) glucan synthase subunit',
    'fks1': 'gow-fungal-wall: echinocandin target, resistance hotspots',
    'penicillin': 'vollmer-peptidoglycan: penicillin-binding proteins, whose transpeptidase domain catalyses peptidoglycan cross-linking',
    'beta-lactam': 'vollmer-peptidoglycan: beta-lactam-resistant strains carry more 3-3 cross-links',
    'vancomycin': 'vollmer-peptidoglycan: binds the terminal D-Ala-D-Ala of the peptide stem; D-Lac or D-Ser at position 5 lowers affinity',
    'lysozyme': 'vollmer-peptidoglycan: specifically degrades peptidoglycan; degradation during growth causes lysis',
}

# Anything matching this that is not in ALLOWED is reported.
# Biomolecules, stains and structural chemistry are not therapeutic agents; the first
# version of this pattern caught them by suffix alone, which buried the real findings.
NOT_AGENTS = {
    'acetylglucosamine', 'glucosamine', 'acetylmuramic', 'phosphatidylethanolamine',
    'phosphoethanolamine', 'ethanolamine', 'phosphatidylcholine', 'phosphatidylserine',
    'adenosine', 'histamine', 'somatostatin', 'methenamine', 'dopamine', 'adrenaline',
    'noradrenaline', 'acetylcholine', 'serotonin', 'melatonin', 'thyroxine', 'cysteine',
    'threonine', 'methionine', 'glutamine', 'asparagine', 'arginine', 'lysine',
    'hyaluronidase', 'creatinine', 'guanosine', 'cytosine', 'thymidine', 'uridine',
}

AGENT_RE = re.compile(
    r'\b([a-z]{4,}(?:cillin|mycin|micin|conazole|afungin|azole|cycline|'
    r'penem|floxacin|sporin|fungin|vudine|ovir))\b'
    r'|\b(terbinafine|flucytosine|allylamine|nystatin|squalene epoxidase|'
    r'efflux pump|rifampicin|isoniazid|metronidazole|chloramphenicol|daptomycin|'
    r'fosfomycin|chlorhexidine|aciclovir|co-trimoxazole|trimoxazole)\b', re.I)

# A figure is acceptable when the sentence says where it comes from.
ATTRIB_RE = re.compile(
    r'\b(record|records|state|states|describe|describes|report|reports|according to|'
    r'give|gives|identif|McGinnis|Tyring|Gow|Alberts|Cooper|Baron|Silhavy|Vollmer|'
    r'SEER|StatPearls|OpenStax|NEI|NIDCD|the source)', re.I)
NUM_RE = re.compile(
    r'(\b\d+(?:\.\d+)?\s*(?:per cent|%)|'
    r'\b\d+(?:\.\d+)?\s*(?:to|–|-)\s*\d+(?:\.\d+)?\s*(?:per cent|%|nm|µm|um|mm|cm|kDa)|'
    r'\b\d+(?:\.\d+)?\s*(?:nm|µm|um|kDa|litres per|mL per))')

problems = []
for f in sorted(list(SEC.glob('*/*/articles/*.md')) + list(SEC.glob('*/*/chapter.md'))):
    text = f.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    if not m:
        continue
    front, body = json.loads(m.group(1)), m.group(2)
    where = f.relative_to(SEC).as_posix()

    for hit in AGENT_RE.finditer(body):
        term = (hit.group(1) or hit.group(2)).lower()
        if term in NOT_AGENTS or term in ALLOWED:
            continue
        if any(term.startswith(a) or a.startswith(term) for a in ALLOWED):
            continue
        problems.append(f'{where}: names "{term}" — no registered source is recorded as '
                        f'supporting it (add it to ALLOWED only after checking a source)')

    for sentence in re.split(r'(?<=[.!?])\s+', body):
        for hit in NUM_RE.finditer(sentence):
            if ATTRIB_RE.search(sentence):
                continue
            problems.append(f'{where}: unattributed figure "{hit.group(0).strip()}" — '
                            f'say which source gives it, or remove it')

for p in problems:
    print(' -', p)
print(f'\nChecked {len(list(SEC.glob("*/*/articles/*.md")))} articles '
      f'and {len(list(SEC.glob("*/*/chapter.md")))} chapters against '
      f'{len(ALLOWED)} source-backed terms.')
if problems:
    print(f'CLAIM CHECK FAIL: {len(problems)} item(s) to resolve')
    raise SystemExit(1)
print('CLAIM CHECK PASS: no unsourced named agents and no unattributed figures.')
