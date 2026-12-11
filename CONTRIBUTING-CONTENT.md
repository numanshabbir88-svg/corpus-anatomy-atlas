# How to add a chapter package

A chapter publishes only when **all** of these exist and pass the build guards:

```
content/sections/<section>/<chapter-slug>/chapter.md
content/sections/<section>/<chapter-slug>/diagram.svg
content/sections/<section>/<chapter-slug>/articles/1-<slug>.md   (exactly five, numbered 1..5)
```

Anything incomplete is listed on the section page as "in preparation" and generates no page,
so a half-finished chapter can never ship as thin content.

## File format

Each `.md` file is a JSON front-matter block between `---` lines, then a small Markdown subset:
`## ` and `### ` headings, paragraphs, `- ` bullets, `[text](/path/)` links, `**bold**`.

### chapter.md front matter

```json
{
 "title": "...",            // + " | Corpus" must total 30-70 characters
 "h1": "...",
 "description": "...",      // 120-160 characters, unique site-wide
 "lead": "...",             // one or two sentences under the H1
 "updated": "YYYY-MM-DD",
 "caption": "...",          // figure caption; must say it is a schematic, not to scale
 "structures": [ {"name": "...", "note": "..."} ],   // every labelled part of the diagram
 "sources": ["id", "id"]    // ids from content/sources.json; at least two with use:"cite"
}
```

Body: at least **600 words**.

### article front matter

```json
{
 "slug": "kebab-case",
 "title": "...",            // + " | Corpus" must total 30-70 characters, unique site-wide
 "h1": "...",
 "description": "...",      // 120-160 characters, unique site-wide
 "angle": "...",            // short label; the five articles must take five different angles
 "objective": "...",        // one sentence learning objective
 "updated": "YYYY-MM-DD",
 "sources": ["id", "id"]    // at least two ids whose use is "cite"
}
```

Body: at least **700 words** (aim 700-900), at least three `## ` sections, and at least one
internal `[link](/path/)`.

## Rules the build enforces (it fails, loudly, rather than shipping)

- word-count floors; three H2 minimum per article
- unique titles and descriptions site-wide
- **no paragraph over 120 characters may appear twice anywhere** (blocks recycled prose)
- every `sources` id must exist in `content/sources.json`, and at least two must be citable
- every internal link must resolve in the production build (`scripts/audit_links.py`)
- diagram must be `role="img"` with `<title id>` and `<desc id>`, no external refs, no `<script>`

## Writing conventions

- Five genuinely different angles per chapter, e.g. structural overview, molecular
  organization, function, differences across groups, clinical or biological significance.
- Each article links back to its parent chapter and to at least one sibling article.
- Only link to chapters that are already published, or to siblings inside the chapter you are
  writing. A link to an unwritten chapter breaks the build.
- Attribute a specific claim to the source that supports it ("Silhavy and colleagues describe...").
  Never invent an author, finding, figure or URL. Never add entries to `sources.json`:
  if a needed source is not registered, write around it using registered ones.
- Say plainly when something is species-dependent rather than universal.
- Diagrams are schematics: captions and alt text must never imply a photograph or micrograph.

## Verify before finishing

```bash
cd <repo>
export URL=https://corpus-anatomy-atlas.netlify.app CONTEXT=production
python3 scripts/sync_spa_faq.py && python3 build_seo.py && python3 build_ai_knowledge.py \
  && python3 verify_seo.py && python3 scripts/check_sources.py && python3 scripts/check_claims.py \
  && python3 scripts/audit_links.py && python3 scripts/build_visual_pending.py \
  && python3 scripts/build_manifest.py && npm test
```

All four must pass. The build prints the exact file and reason on failure.

---

## Human Anatomy: articles attached to existing chapter pages

The 74 Human Anatomy chapters **already exist** as pages at `/learn/<chapter-slug>/`,
built from `seo/chapters/*.json` by `build_seo.py`. Do **not** rewrite them, and do
**not** create `chapter.md` or `diagram.svg` for them.

What is missing is five articles per chapter. Write them here:

```
content/sections/human-anatomy/<chapter-key>/articles/1-<name>.md
                                                      ... 5-<name>.md
```

`<chapter-key>` is the key in `content/anatomy-assignments.json` (e.g. `heart`,
`brachialplexus`). That file also gives, for each chapter:

- `slug` and `chapter_url` — the existing page the articles hang off
- `title` and `system`
- `allowed_source_ids` — **the only source IDs these articles may cite**

The build publishes each article at `/learn/<chapter-slug>/<article-slug>/`, injects a
"Five articles on X" section into the chapter page, and writes breadcrumbs, `Article`
and `BreadcrumbList` schema and the reference list automatically.

### Front matter for an attached article

Identical to a section article, with no `caption`/`structures`:

```json
{
 "slug": "heart-chambers-and-valves",
 "title": "Heart Chambers and Valves: One-Way Flow",
 "h1": "The Four Chambers and Four Valves: How the Heart Enforces One-Way Flow",
 "description": "120-160 characters, unique across the whole site.",
 "angle": "Chambers and valves",
 "objective": "One sentence, starting with a verb.",
 "updated": "2026-12-07",
 "sources": ["seer-heart-structure", "seer-heart-physiology", "openstax-ap2e"]
}
```

### Rules that the build enforces, and will fail on

- **700 words minimum** per article; aim for 700–900.
- **Three or more `## ` sections.**
- `title` + `" | Corpus"` must be **30–70 characters**; `description` **120–160**.
  Both must be **unique across every page on the site**.
- **At least two** of the `sources` must be `use: "cite"` in `content/sources.json`.
  Every ID must already exist there — unknown IDs stop the build. **Never add a source
  to `content/sources.json`**: if the whitelist does not cover the point you want to
  make, make a different point.
- No paragraph over 120 characters may be repeated anywhere on the site.
- Each article needs **at least one internal link in its body**. Use
  `/learn/<other-chapter-slug>/` for another chapter, or
  `/learn/<this-chapter-slug>/<sibling-article-slug>/` for a sibling. A link to a
  sibling must match that sibling's `slug` exactly, or the link audit fails.

### Writing conventions

- Five genuinely different angles. Structure, mechanism, blood/nerve supply,
  development or growth, and clinical significance is a reliable spread, but choose
  what suits the chapter.
- Explain *why* a structure is as it is. Reasoning the reader can reuse beats lists.
- British spelling. No first person. No "in conclusion".
- **Invent nothing**: no authors, dates, DOIs, journal titles, statistics, named
  studies, prevalence figures or URLs. State anatomy and physiology that the
  whitelisted sources support. Where something is variable between individuals, say so
  rather than giving a figure.
- Do not copy or closely paraphrase textbook wording. Write from understanding.
- No claim of expert review, and no clinical advice.

### Check your work

After each chapter, run:

```
python3 scripts/check_content.py human-anatomy/<chapter-key>
```

It lists every defect in that chapter and exits 0 only when a complete package is
clean. Fix until clean before starting the next chapter.
