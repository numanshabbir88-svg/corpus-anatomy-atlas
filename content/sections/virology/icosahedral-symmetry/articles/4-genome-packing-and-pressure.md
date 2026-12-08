---
{
 "slug": "genome-packing-and-pressure",
 "title": "Genome Packing and Pressure in Capsids",
 "h1": "Genome Packing and Pressure: Filling a Container of Fixed Volume",
 "description": "How icosahedral capsids are filled: charge neutralization, packaging motors, pressure inside the shell, headful packaging and release under tension.",
 "angle": "Physical function",
 "objective": "Explain how a genome is condensed into a fixed internal volume and what consequences the resulting pressure has.",
 "updated": "2026-12-07",
 "sources": ["gelderblom-virus", "baron-structure", "alberts-bilayer"]
}
---
## A container with a fixed interior

The defining practical difference between icosahedral and helical architecture is that an icosahedral shell has a volume set by its own geometry. The genome must fit into it. Everything in this article follows from that one constraint, and the geometry that imposes it is described in [icosahedral symmetry](/virology/icosahedral-symmetry/).

## Why packing is hard

A nucleic acid is a long, stiff, uniformly negatively charged polymer. Three properties make it resist being packed.

- **Charge.** Every phosphate repels every other, so the molecule resists being brought close to itself.
- **Stiffness.** The double helix in particular has a substantial persistence length and does not like to bend sharply.
- **Length.** The molecule is far longer than the container, so it must be looped and coiled many times over.

Packing therefore costs energy, and that energy has to come from somewhere.

## Neutralizing the charge

The first part of the solution is electrostatic. Charge is offset by positively charged partners, which may be basic regions on the inner surface of the shell, small basic proteins packaged along with the genome, or small basic molecules such as polyamines. Counterions from the surroundings help as well.

Once charge is screened, the molecule becomes much more compliant, and the remaining cost is mostly bending and crowding. The same principle operates in cells, which compact their own nucleic acid with basic proteins, but the viral version is simpler and is specified by the virus.

## Two routes to a filled shell

### Co-assembly

In many viruses with small genomes, shell and genome assemble together. Capsid protein binds the nucleic acid, often starting at a packaging signal, and the shell closes around the condensing complex. No motor is needed, because the favourable free energy of protein binding does the work, and the genome is condensed as a consequence of being bound rather than being forced in.

### Pumping into a preformed shell

Viruses with large double-stranded DNA genomes generally build an empty shell first, often around a temporary internal scaffold that is later removed, and then pump the genome in through a portal at one vertex. The pump is an enzyme that consumes energy supplied by the infected cell.

This route is genuine mechanical work, and the resistance rises as the shell fills, so the last part of the genome is the hardest to insert. Shells of this kind must be strong, and they are typically reinforced by accessory proteins and matured by cutting their subunits so that the structure can rearrange into a tougher form.

## Pressure inside the shell

The result of pumping a long charged polymer into a small space is internal pressure. A filled shell is under tension, with the nucleic acid pressing outward.

Several observations follow.

- **The shell must be built to withstand it.** Maturation steps that stiffen a capsid typically happen before or during packaging for exactly this reason.
- **Pressure assists ejection.** When the particle later opens, part of the force driving the genome out comes from the pressure stored inside it, which is one reason a genome can leave a particle without a motor pulling it.
- **Over- or under-filling is detectable.** Particles containing too little nucleic acid are less dense and behave differently on purification, which is how empty and full particles are separated in the laboratory.

## Headful packaging

Some viruses do not measure their genome by sequence at all. They pump nucleic acid until the shell is full and then cut it, so the amount packaged is set by the capacity of the container rather than by the ends of the genome. A consequence is that successive particles may carry slightly overlapping lengths of the same sequence.

This is a neat illustration of how a fixed interior volume becomes a biological parameter: the container measures the contents.

## Consequences for genome size

Because the interior is fixed, genome length is constrained by the shell. A virus whose genome grows must either compact it better, build a larger shell, or fail to package it. Changing the shell means changing the triangulation number, which requires changes in the protein itself, so these are not small adjustments.

The contrast with helical architecture is sharp, since a helical coat has no fixed volume and lengthens with its genome. The trade-offs are discussed in [why helical design persists](/virology/helical-symmetry/why-helical-design-persists/).

## What a packed genome is not

Two clarifications. The packed nucleic acid is not a chromosome in any cellular sense: it is not being transcribed, not being repaired and not organized for gene regulation while in the particle. And the pressure inside a capsid is not the result of any activity by the virion, which has no metabolism and spends nothing; it is stored energy put there during assembly at the host cell's expense.

A useful comparison comes from membrane biology. Alberts and colleagues describe how bilayers resist being stretched but deform readily by bending, which is why cells use membranes to enclose compartments at low energetic cost. A protein shell behaves oppositely: it is stiff and must be built strong enough to resist its own contents. That difference is part of why enveloped and naked particles are assembled in such different ways. The scaling limits of protein shells are examined in [how large an icosahedral shell can be](/virology/icosahedral-symmetry/how-large-an-icosahedral-shell-can-be/).
