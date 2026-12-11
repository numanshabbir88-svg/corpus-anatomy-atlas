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

## Illustrations and review status (2026-12-09)

AI-generated conceptual, 3D-style illustrations have been added across selected
histology, bacteriology, virology and mycology chapters. Their provenance is recorded here and in the manifest. Captions describe them as
conceptual illustrations, not to scale, and not micrographs. Some chapters now use curated clickable visual guides in place of their earlier SVG diagrams.
The illustrations are simplified and require scientific expert review before their accuracy can be relied upon.
The existing procedural bacterial morphology rendering is retained. The remaining chapters
still need individual images; see `content/visual-pending.json` for the current inventory.

The earlier full-size image download limitation was specific to the previous session and is
not a current build dependency. Every generated image and its provenance is recorded in
`content/visual-provenance.json`; responsive WebP variants are included in the repository.

## Interactive visual guide rollout

Interactive chapter pages display conceptual illustrations with curated, keyboard-accessible links to relevant article sections. Their underlying SVG files remain in the source package, but are not displayed on converted chapter pages. See `content/visual-pending.json` for each page’s current layout and illustrations. Images and label locations still require expert review.
