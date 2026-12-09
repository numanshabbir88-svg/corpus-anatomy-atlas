---
{
 "slug": "why-the-icosahedron",
 "title": "Why Viruses Use the Icosahedron",
 "h1": "Why the Icosahedron: Sixty Equivalent Positions and the Shape Nearest a Sphere",
 "description": "Why viruses adopt icosahedral shells: rotational axes, the sixty equivalent positions, closeness to a sphere, and the limits of other closed arrangements.",
 "angle": "Geometry and first principles",
 "objective": "Derive from symmetry why the icosahedron is the preferred arrangement for a closed protein shell.",
 "updated": "2026-12-07",
 "sources": ["gelderblom-virus", "baron-structure", "ictv-taxonomy"]
}
---
## The question behind the shape

Suppose a virus must build a closed container from many copies of one protein. What shape should it be? The answer is not arbitrary, and working it out from symmetry explains why icosahedral shells appear in families that are otherwise unrelated. The parent chapter, [icosahedral symmetry](/virology/icosahedral-symmetry/), summarizes the conclusion; this article shows where it comes from.

## Identical subunits want identical surroundings

A protein has one shape, so it makes one set of contacts. If every copy in a shell is to bind its neighbours in the same way, every copy must sit in the same local environment. That is a strong constraint, because a closed surface cannot place units identically unless the arrangement has the right symmetry.

A symmetry operation here means a rotation that leaves the structure looking the same. If a shape has sixty such rotations, then sixty subunits can be placed so that each is carried onto another by one of the rotations, which is exactly the condition for identical surroundings.

## Counting the rotations of an icosahedron

The icosahedron has three kinds of rotational axis.

- **Six five-fold axes**, each passing through a pair of opposite vertices. Rotating by a fifth of a turn about one of them leaves the solid unchanged.
- **Ten three-fold axes**, each through a pair of opposite triangular faces.
- **Fifteen two-fold axes**, each through a pair of opposite edge midpoints.

Adding up the distinct rotations gives sixty. No other arrangement of a closed surface built from regular faces offers more. The tetrahedron, cube and octahedron have fewer, and the dodecahedron has the same symmetry as the icosahedron, being its geometric dual.

So sixty is the ceiling for strictly identical placement, and the icosahedron reaches it.

## Closeness to a sphere

Symmetry is not the only criterion. A container should enclose as much volume as possible for the protein spent on its surface, and of the regular solids the icosahedron is the one closest to a sphere. Having many faces, it bulges less and wastes less.

For a virus packaging a long nucleic acid this is a real economy. The same number of subunits arranged as a cube would enclose less space, and a flatter arrangement less still.

## Why not simply build a sphere

A sphere is better than any polyhedron on volume grounds, but it cannot be tiled by identical units in identical environments. A curved surface built from repeated subunits is always, at some level of description, a polyhedron, and the icosahedral arrangement is the best approximation available. Larger shells look increasingly round precisely because they contain more subunits and their facets are shallower.

## The limit of sixty, and what viruses do about it

Sixty copies of a protein of ordinary size enclose a space suitable only for a small genome. Most viruses need more room, and more room means more subunits, which means abandoning strict equivalence.

The classical answer is quasi-equivalence: the same protein occupies positions that are similar but not identical, adopting slightly different conformations in each, so that a larger shell can still be built from one gene product. The bookkeeping for this is the triangulation number, examined in [triangulation numbers and the capsid lattice](/virology/icosahedral-symmetry/triangulation-numbers-and-the-lattice/).

## Alternative ways to make a shell bigger

Quasi-equivalence is not the only route, and two others are used.

- **More than one protein.** Some shells are built from two or more distinct proteins, each occupying a defined class of position. This buys flexibility at the cost of extra genes.
- **Accessory proteins.** Larger shells often add proteins that lie across the junctions between clusters, acting as cement, or that form temporary internal scaffolds during assembly.

Gelderblom's structural account of virion architecture notes that larger viruses frequently combine features in ways that no single symmetry describes, and these additions are part of that picture.

## Pentamers are geometrically compulsory

One result from this geometry is worth stating early because it recurs throughout the chapter. A sheet made only of six-fold clusters is flat: six-fold symmetry tiles a plane and does not curve. Introducing a five-fold cluster forces curvature, and closing a surface requires exactly twelve of them.

Every closed icosahedral shell therefore has twelve pentameric vertices, regardless of size, while the number of hexameric clusters grows. That is not a biological preference; it is a constraint on surfaces, and the same arithmetic governs any closed network of this kind.

## What the symmetry does not determine

Symmetry fixes positions, not chemistry. It says nothing about which protein is used, how strongly subunits bind, whether the shell is enveloped, or how the genome gets in. Two viruses can share a triangulation number and have nothing else in common, and the classification maintained by the International Committee on Taxonomy of Viruses groups families mainly by sequence relationships rather than by shape, so shared symmetry is not evidence of close relationship.

## A final contrast

It helps to compare this with structures that do depend on maintenance. The structural account of cellular organization by Salton and Kim describes walls and membranes that a living cell synthesizes, repairs and remodels throughout its life. An icosahedral capsid is nothing like that. Its regularity is a consequence of one protein's shape and of the arithmetic of closed surfaces, settled during assembly and unchanged afterwards until the shell is deliberately taken apart. How that arithmetic scales up is the subject of [how large an icosahedral shell can be](/virology/icosahedral-symmetry/how-large-an-icosahedral-shell-can-be/).
