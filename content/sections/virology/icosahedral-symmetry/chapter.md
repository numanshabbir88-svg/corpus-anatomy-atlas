---
{
 "title": "Icosahedral Symmetry in Virus Particles",
 "h1": "Icosahedral Symmetry: Why So Many Viruses Are Twenty-Sided",
 "description": "Icosahedral symmetry in viruses: rotational axes, the sixty equivalent positions, triangulation numbers, pentameric vertices and genome under pressure.",
 "lead": "An icosahedron is the shape that lets the largest number of identical subunits sit in identical surroundings. This chapter explains the symmetry itself, how viruses exceed its sixty-subunit limit, and what the resulting shells can and cannot do.",
 "updated": "2026-12-07",
 "caption": "Original schematic of icosahedral symmetry: the solid with its rotational axes, a flat triangulation lattice, and a shell with pentameric vertices enclosing a packed genome; schematic only, not to scale.",
 "structures": [
  {"name": "Triangular face", "note": "one of twenty equivalent faces of the icosahedron"},
  {"name": "Five-fold axis", "note": "axis through a vertex; rotation by a fifth of a turn leaves the shape unchanged"},
  {"name": "Three-fold axis", "note": "axis through the centre of a face"},
  {"name": "Two-fold axis", "note": "axis through the midpoint of an edge"},
  {"name": "Pentamer", "note": "cluster of five subunits occupying a vertex; twelve per closed shell"},
  {"name": "Hexamer", "note": "cluster of six subunits filling the faces; the number grows with shell size"},
  {"name": "Packed genome", "note": "nucleic acid condensed inside the fixed internal volume of the shell"}
 ],
 "sources": ["gelderblom-virus", "baron-structure", "ictv-taxonomy", "lefkowitz-ictv"]
}
---
## The symmetry, stated plainly

An icosahedron has twenty triangular faces, twelve vertices and thirty edges. Its symmetry is usually described by its rotational axes: six axes of five-fold symmetry through opposite vertices, ten of three-fold symmetry through opposite faces, and fifteen of two-fold symmetry through opposite edges. Counting all the rotations that leave the solid looking unchanged gives sixty.

That number sixty is the reason the shape matters in virology. If a shell is built with one subunit per rotational operation, then sixty identical subunits can occupy sixty positions that are equivalent in every respect: each makes exactly the same contacts with its neighbours, in exactly the same geometry. No other closed arrangement allows so many identical units to be placed identically.

Gelderblom's structural account treats icosahedral and helical symmetry as the two basic capsid architectures, and the broader description of shells built from repeated subunits is given in [capsid and capsomeres](/virology/capsid-and-capsomeres/).

## Why a virus wants this

Three arguments converge on the icosahedron.

- **Genetic economy.** One small protein, copied many times, builds a large container. A single gene therefore encodes the whole shell.
- **Self-correction.** Identical subunits making identical contacts assemble into a regular structure without any template or blueprint, and errors tend not to propagate.
- **Volume for the protein used.** The icosahedron is the Platonic solid closest to a sphere, so it encloses a large volume for a given surface, which matters when the contents are a long nucleic acid.

A shell of exactly sixty subunits is the ideal case. Very small viruses approach it, but sixty copies of a modest protein enclose only a small volume, so most viruses need something larger.

## Going beyond sixty: quasi-equivalence

Adding more subunits to a closed icosahedral shell means giving up strict equivalence. Positions can no longer be identical, so subunits must adopt slightly different conformations depending on where they sit. This is quasi-equivalence, and the classical description of it is the triangulation number, T.

The number of subunits in a shell is sixty multiplied by T, so T=3 gives 180 subunits and T=7 gives 420. T itself is not free to take any value: it is given by h squared plus h times k plus k squared, for whole numbers h and k, which allows 1, 3, 4, 7, 9, 12, 13 and so on, but not 2, 5, 6 or 8.

The practical reading is that larger T means a larger shell made of more copies of the same protein, with more positions in which that protein must adopt a slightly different form.

## Pentamers and hexamers

In a quasi-equivalent shell, subunits cluster. The twelve vertices are always occupied by clusters of five, and the faces by clusters of six. Every closed icosahedral shell has exactly twelve pentameric vertices, whatever its size, while the number of hexameric clusters increases with T.

The twelve are not optional. A sheet built only of six-fold clusters stays flat; curvature requires the insertion of five-fold clusters, and closing a surface requires exactly twelve of them. That is a geometric necessity rather than a biological choice.

## Consequences of a fixed internal volume

Unlike a helical coat, an icosahedral shell has a volume set by its own geometry. The genome must fit inside it, and this has several knock-on effects.

- **Genome size is constrained** by the container, so changes in genome length are limited by the shell rather than free.
- **The nucleic acid must be condensed**, usually by neutralizing its charge with basic protein regions or small basic molecules.
- **The contents are under pressure**, because a long polymer forced into a small space pushes back, and the shell must withstand that.
- **Many of these viruses need a packaging motor**, an enzyme that uses energy supplied by the cell to pump the genome into a preformed shell.

## Where the symmetry is found and where it is modified

Icosahedral shells are found throughout the virus world: in families with DNA genomes and with RNA genomes, in viruses of bacteria, plants and animals, naked and enveloped. Where the particle is enveloped, the shell is an interior structure and the membrane lies outside it.

Several modifications of the ideal shape occur. Tailed bacteriophages have icosahedral heads, sometimes elongated into prolate forms with extra rows of hexameric clusters inserted between two icosahedral caps, and one vertex replaced by a specialized portal through which the genome enters. Gelderblom describes architectures of this kind as complex, since no single symmetry describes the whole virion. Which families are placed where is a matter for the classification maintained by the International Committee on Taxonomy of Viruses, and because that hierarchy rests largely on sequence relationships, symmetry is a descriptive character rather than a defining one.

## What an icosahedral shell is not

A closing clarification. A capsid is not a cell wall and not a membrane: the structural account of cellular organization by Salton and Kim describes walls that a living cell builds, repairs and remodels, whereas a capsid is assembled once, carries no metabolism and is taken apart during entry. The regularity of a virus shell comes from protein geometry, not from maintenance.

The articles in this chapter take up the mathematics of the symmetry, triangulation numbers and the lattice behind them, what happens at the twelve vertices, the genome packed inside under pressure, and how far the design can be scaled.
