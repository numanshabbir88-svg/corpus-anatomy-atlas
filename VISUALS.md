# Visual assets: how they are made, and the current limitation

Every visual in the new educational sections is original to Corpus Anatomy Atlas. Provenance for
each generated raster asset is recorded in `content/visual-provenance.json`, and the per-chapter
manifest (`content/manifest.json`) records whether each asset was generated, integrated, given alt
text and checked for visual accuracy.

## Two kinds of visual

**1. Labelled SVG diagrams** (`content/sections/<section>/<chapter>/diagram.svg`)

Hand-authored vector diagrams. These carry the precise labels, leader lines, layer boundaries and
molecular detail that teaching requires, and they stay sharp at any size with no image payload
problem. Each is `role="img"` with a `<title>` and a long `<desc>` naming every structure shown, so
screen-reader users get the same information. `tests/sections-content.test.mjs` fails the build if a
diagram lacks these, or if it references an external resource.

**2. Procedural 3D renders** (`scripts/render3d.py` → `img/{webp,medium,thumb}/<name>.webp`)

A signed-distance-field ray marcher written for this project. Geometry is placed explicitly in code,
so every structure in a render is a deliberate, scientifically chosen shape, and the scene is
reproducible from source. Renders are published at the same three widths as the existing anatomy
plates (1200 / 1024 / 480) and served with `srcset`. They are **not** AI-generated images and are
never described as micrographs.

Run one with:

    python3 scripts/render3d.py <scene> <output-name>

## Current limitation: photoreal 3D renders cannot be integrated

The existing site plates (for example `img/webp/heart.webp`) are glossy, photoreal 3D medical
illustrations. Matching that style for the new microbiology sections needs a generative image model.

Status as of 2026-12-07:

- An image generator **is** reachable from this session and does produce a realistic bacterial-cell
  render, so the capability exists.
- The generated file is returned to the workspace only as a **199 × 150 preview**, and the build
  environment's network policy **blocks the download host** (HTTP 403 at the egress proxy).
- The site's plates are 1200 px wide, so a 199 px preview cannot be used without destructive
  upscaling, which the project's image rules forbid.

**To lift this:** allow the image provider's domains for the session on claude.ai
(Settings → Capabilities; on a Team/Enterprise plan an admin sets this under Organization settings →
Capabilities). Once full-size files can be fetched, photoreal renders can be reviewed for scientific
accuracy and integrated alongside the diagrams, with provenance recorded in
`content/visual-provenance.json` and `ai_generated` set to `true`.

Until then, chapters ship with a labelled SVG diagram plus, where it adds teaching value, a
procedural 3D render. No placeholder is ever counted as a delivered asset.
