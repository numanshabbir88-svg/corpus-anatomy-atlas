// Guards the educational-section sources so a partial or duplicated package can never ship.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { join } from 'node:path';

const root = new URL('..', import.meta.url).pathname;
const secDir = join(root, 'content', 'sections');
const sources = JSON.parse(readFileSync(join(root, 'content', 'sources.json'), 'utf8'));
const sections = readdirSync(secDir).filter(f => f.endsWith('.json')).map(f => JSON.parse(readFileSync(join(secDir, f), 'utf8')));
const front = file => JSON.parse(readFileSync(file, 'utf8').split('\n---\n')[0].replace(/^---\n/, ''));
const words = file => (readFileSync(file, 'utf8').split('\n---\n').slice(1).join(' ').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').match(/\b[\w’'-]+\b/g) || []).length;

test('chapter inventory slugs are unique within each section', () => {
  for (const s of sections) {
    const slugs = s.chapters.map(c => c.slug);
    assert.equal(new Set(slugs).size, slugs.length, s.id);
  }
});

test('every started chapter is a complete package: chapter, diagram, exactly five articles', () => {
  for (const s of sections) for (const c of s.chapters) {
    const dir = join(secDir, s.id, c.slug);
    if (!existsSync(dir)) continue;
    assert.ok(existsSync(join(dir, 'chapter.md')), `${dir} chapter.md`);
    assert.ok(existsSync(join(dir, 'diagram.svg')), `${dir} diagram.svg`);
    const arts = readdirSync(join(dir, 'articles')).filter(f => f.endsWith('.md'));
    assert.equal(arts.length, 5, `${dir} needs five articles`);
  }
});

test('articles meet length, metadata and verified-source rules', () => {
  const titles = new Set();
  for (const s of sections) for (const c of s.chapters) {
    const adir = join(secDir, s.id, c.slug, 'articles');
    if (!existsSync(adir)) continue;
    for (const f of readdirSync(adir)) {
      const file = join(adir, f), fm = front(file);
      assert.ok(words(file) >= 700, `${f}: ${words(file)} words`);
      assert.ok(fm.description.length >= 120 && fm.description.length <= 160, `${f} description`);
      assert.ok(!titles.has(fm.title), `${f} duplicate title`); titles.add(fm.title);
      const cited = fm.sources.filter(id => { assert.ok(sources[id], `${f}: unknown source ${id}`); return sources[id].use === 'cite'; });
      assert.ok(cited.length >= 2, `${f}: needs two citable sources`);
    }
  }
});

test('diagrams are self-contained accessible SVG with no external references', () => {
  for (const s of sections) for (const c of s.chapters) {
    const f = join(secDir, s.id, c.slug, 'diagram.svg');
    if (!existsSync(f)) continue;
    const svg = readFileSync(f, 'utf8');
    assert.match(svg, /role="img"/); assert.match(svg, /<title id=/); assert.match(svg, /<desc id=/);
    assert.doesNotMatch(svg, /(href|src)="https?:/, `${f} must not load external resources`);
    assert.doesNotMatch(svg, /<script/i);
  }
});
