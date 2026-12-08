---
{
 "slug": "triangulation-numbers-and-the-lattice",
 "title": "Triangulation Numbers and the Capsid Lattice",
 "h1": "Triangulation Numbers and the Lattice: Counting Subunits in a Capsid",
 "description": "Triangulation numbers explained: the h and k lattice steps, which T values are allowed, subunit counts, quasi-equivalence and how shells are described.",
 "angle": "Quantitative description",
 "objective": "Explain how triangulation numbers are derived from a lattice and what they tell you about a capsid.",
 "updated": "2026-12-07",
 "sources": ["gelderblom-virus", "baron-structure", "lefkowitz-ictv"]
}
---
## From a flat sheet to a closed shell

The clearest way to understand triangulation numbers is to start flat. Imagine a sheet of identical clusters arranged in a regular hexagonal pattern, like a honeycomb. Such a sheet can extend indefinitely and stays flat, because six-fold packing tiles a plane.

To close it into a shell, curvature must be introduced, and curvature is introduced by replacing some clusters of six with clusters of five. Exactly twelve such replacements are needed, and where they go determines how large the shell is. The parent chapter, [icosahedral symmetry](/virology/icosahedral-symmetry/), introduces this result; here we count.

## The h and k steps

Take one pentameric cluster on the finished shell and travel across the lattice to the nearest other pentameric cluster. The journey is described by two whole numbers.

- **h**, the number of steps taken along one lattice direction.
- **k**, the number of steps taken after turning to the next lattice direction.

Those two numbers describe the whole shell, because the twelve vertices are all related by the same spacing. The triangulation number is then T equals h squared plus h times k plus k squared.

## Which values are allowed

Working through small whole numbers gives the permitted values.

- h=1, k=0 gives T=1
- h=1, k=1 gives T=3
- h=2, k=0 gives T=4
- h=2, k=1 gives T=7
- h=3, k=0 gives T=9
- h=2, k=2 gives T=12
- h=3, k=1 gives T=13

The sequence continues: 16, 19, 21, 25 and so on. Values such as 2, 5, 6, 8, 10 and 11 cannot be produced by any pair of whole numbers, so no icosahedral shell has them. This is a genuine prediction of the geometry, and it is one of the reasons the scheme has been so useful: it says not only what is possible but what is impossible.

## Counting subunits

The number of protein subunits in a shell is sixty multiplied by T.

- T=1: 60 subunits
- T=3: 180 subunits
- T=4: 240 subunits
- T=7: 420 subunits
- T=13: 780 subunits

Clusters follow a similar arithmetic. There are always twelve pentameric clusters, and the number of hexameric clusters is ten multiplied by the quantity T minus one. So a T=1 shell has twelve pentamers and no hexamers; a T=3 shell has twelve pentamers and twenty hexamers; a T=7 shell has twelve pentamers and sixty hexamers.

Gelderblom's structural account notes that counting the morphological units on a particle was historically a standard way of characterizing a virus, and this arithmetic is why the count was informative.

## Chirality

When h and k are both non-zero and unequal, the lattice can be laid out in two mirror-image ways, so shells such as T=7 come in left-handed and right-handed forms. A particular virus consistently uses one, which is a real structural property determined by the protein rather than a matter of drawing convention.

## Quasi-equivalence, concretely

The reason T matters biologically is that a shell larger than T=1 cannot place every subunit identically. In a T=3 shell, for instance, the same protein occupies three classes of position, and in each class it must adopt a slightly different conformation to fit.

How is that achieved with one protein? Mostly by flexible arms. The folded core of the subunit stays the same while an extended arm at one end takes a different path depending on the position, acting as a switch between conformations. In some viruses an ordered or disordered segment serves the same purpose.

The consequence is that a capsid protein is not a brick but an adaptable unit, and mutations that stiffen it can prevent assembly even without affecting the fold.

## Caveats to the scheme

Triangulation numbers are a model, and real shells depart from it in several ways.

- **Multiple proteins.** Where a shell is built from more than one protein, the classical T description may not apply cleanly, and a shell can be described as pseudo-T to acknowledge that the geometry resembles a given T while the chemistry does not match it.
- **Elongated shells.** Prolate heads, found in some bacteriophages, are built as two icosahedral caps joined by extra rows of hexamers, so a single T does not describe the whole.
- **Special vertices.** Where one vertex is replaced by a portal for genome entry, the symmetry of the finished particle is broken at that point.
- **Flexible shells.** Some particles are irregular enough that a lattice description is only approximate.

## Using T values carefully

Because the hierarchy of virus families now rests mainly on sequence relationships, as recorded in the taxonomy database described by Lefkowitz and colleagues, a shared triangulation number is not evidence of relatedness. Unrelated viruses can share a T value, and closely related ones can differ in theirs.

It is also worth remembering that a T value says nothing about how robust a particle is, whether it is enveloped, or how its genome is packaged. The structural account of cellular organization by Salton and Kim provides a useful contrast: cellular envelopes are described by chemistry and by what they do, whereas T describes only a geometric arrangement. What happens at the twelve special positions is examined in [pentameric vertices and capsid weak points](/virology/icosahedral-symmetry/pentameric-vertices-and-weak-points/).
