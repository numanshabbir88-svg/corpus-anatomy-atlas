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

test('illustrations have accessible text, provenance, and all responsive assets', () => {
  const provenance = JSON.parse(readFileSync(join(root, 'content', 'visual-provenance.json'), 'utf8'));
  for (const s of sections) for (const c of s.chapters) {
    const file = join(secDir, s.id, c.slug, 'chapter.md');
    if (!existsSync(file)) continue;
    for (const render of front(file).renders || []) {
      assert.match(render.image, /^[a-z0-9-]+$/, `${file}: unsafe image name`);
      assert.ok(render.alt?.trim(), `${file}: missing alt text`);
      assert.ok(render.caption?.trim(), `${file}: missing image caption`);
      assert.ok(provenance[render.image], `${file}: missing image provenance`);
      for (const variant of ['webp', 'medium', 'thumb']) {
        const path = join(root, 'img', variant, `${render.image}.webp`);
        assert.ok(existsSync(path) && statSync(path).size > 0, `${file}: missing ${variant} image`);
      }
      if (provenance[render.image].ai_generated) {
        assert.match(render.caption, /conceptual illustration/i, `${file}: image must be identified as conceptual`);
        assert.match(render.caption, /not a micrograph/i, `${file}: conceptual image must be distinguished from micrograph`);
        assert.ok(provenance[render.image].scientific_review, `${file}: review status must be recorded internally`);
      }
    }
  }
});

test('curated visual-guide labels point to real article sections and valid images', () => {
  let count = 0;
  for (const s of sections) for (const c of s.chapters) {
    const file = join(secDir, s.id, c.slug, 'chapter.md');
    if (!existsSync(file)) continue;
    const chapter = front(file), renders = chapter.renders || [];
    const imageNames = new Set(renders.map(r => r.image));
    if (chapter.visual_layout === 'interactive') {
      assert.ok(renders.length >= 2, `${file}: interactive guide needs two curated illustrations`);
      assert.ok(renders.every(r => r.hotspots?.length), `${file}: each illustration needs curated labels`);
    }
    const dir = join(secDir, s.id, c.slug, 'articles');
    const articles = readdirSync(dir).filter(f => f.endsWith('.md')).map(f => ({ file: join(dir, f), front: front(join(dir, f)) }));
    for (const article of articles) for (const name of article.front.visuals || []) {
      assert.ok(imageNames.has(name), `${article.file}: image not in chapter`);
    }
    for (const render of renders) for (const pin of render.hotspots || []) {
      count++;
      assert.ok(pin.name?.trim());
      for (const coordinate of [...pin.point, ...pin.label]) assert.ok(coordinate >= 0 && coordinate <= 100);
      const match = pin.href.match(new RegExp(`^/${s.slug}/${c.slug}/([a-z0-9-]+)/#([a-z0-9-]+)$`));
      assert.ok(match, `${file}: invalid destination ${pin.href}`);
      const article = articles.find(a => a.front.slug === match[1]);
      assert.ok(article, `${file}: missing article ${match[1]}`);
      const headings = [...readFileSync(article.file, 'utf8').matchAll(/^## (.+)$/gm)].map(m => m[1].toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60));
      assert.ok(headings.includes(match[2]), `${file}: missing target heading ${match[2]}`);
    }
  }
  assert.ok(count > 0, 'at least one curated label should be tested');
});

test('article-specific annotated illustrations have valid assets and local destinations', () => {
  const provenance = JSON.parse(readFileSync(join(root, 'content', 'visual-provenance.json'), 'utf8'));
  let count = 0;
  for (const s of sections) for (const c of s.chapters) {
    const dir = join(secDir, s.id, c.slug, 'articles');
    if (!existsSync(dir)) continue;
    for (const name of readdirSync(dir).filter(n => n.endsWith('.md'))) {
      const file = join(dir, name), article = front(file);
      const headings = [...readFileSync(file, 'utf8').matchAll(/^## (.+)$/gm)].map(m => m[1].toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60));
      for (const render of article.article_renders || []) {
        count++;
        assert.match(render.image, /^[a-z0-9-]+$/);
        assert.ok(provenance[render.image]?.scientific_review, `${file}: review status required`);
        assert.ok(render.alt?.trim() && render.caption?.trim());
        for (const variant of ['webp', 'medium', 'thumb']) assert.ok(statSync(join(root, 'img', variant, `${render.image}.webp`)).size > 0);
        assert.ok(render.hotspots?.length);
        for (const pin of render.hotspots) {
          assert.ok(pin.name?.trim());
          assert.equal(pin.point.length, 2); assert.equal(pin.label.length, 2);
          for (const coordinate of [...pin.point, ...pin.label]) assert.ok(Number.isFinite(coordinate) && coordinate >= 0 && coordinate <= 100);
          const prefix = `/${s.slug}/${c.slug}/${article.slug}/#`;
          assert.ok(pin.href.startsWith(prefix), `${file}: labels must link to their own article`);
          assert.ok(headings.includes(pin.href.slice(prefix.length)), `${file}: missing label target`);
        }
      }
    }
  }
  assert.ok(count > 0, 'expected at least one annotated article illustration');
});

test('curated article FAQs have exactly five distinct useful question-answer pairs', () => {
  let curated = 0;
  for (const section of readdirSync(secDir)) {
    const sectionPath = join(secDir, section);
    if (!statSync(sectionPath).isDirectory()) continue;
    for (const chapter of readdirSync(sectionPath)) {
      const articles = join(sectionPath, chapter, 'articles');
      if (!existsSync(articles)) continue;
      for (const name of readdirSync(articles).filter(n => n.endsWith('.md'))) {
        const file = join(articles, name), faqs = front(file).faqs;
        if (faqs === undefined) continue;
        curated++;
        assert.equal(faqs.length, 5, `${file}: requires five FAQs`);
        assert.equal(new Set(faqs.map(f => f.question.trim().toLowerCase())).size, 5, `${file}: duplicate questions`);
        for (const { question, answer } of faqs) {
          assert.ok(question.trim().endsWith('?') && question.trim().length >= 10 && question.length <= 200, file);
          assert.ok(answer.trim().length >= 20 && answer.length <= 600, file);
          assert.doesNotMatch(question + answer, /[<>]/, `${file}: FAQ must be plain text`);
        }
      }
    }
  }
  assert.ok(curated >= 10, 'expected at least the initial ten curated articles');
});
