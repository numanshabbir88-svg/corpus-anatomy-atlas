---
{
 "slug": "plasmid-replication-and-copy-number",
 "title": "Plasmid Replication and Copy Number",
 "h1": "Plasmid Replication, Copy Number Control and Stable Inheritance",
 "description": "How plasmids copy themselves and stay inherited: origin firing, negative feedback on copy number, partition systems, multimer resolution and segregational loss.",
 "angle": "Molecular mechanism",
 "objective": "Explain how plasmid replication is initiated and regulated, and how plasmids ensure that daughter cells receive copies.",
 "updated": "2026-12-07",
 "sources": ["lloyd-plasmids", "dewan-plasmids", "dame-chromosome"]
}
---
## The replicon at the centre of everything

Strip a plasmid down to its essentials and what remains is a replicon: an origin of replication plus whatever is needed to act on it. Everything else a plasmid carries is cargo. This is why discussions of plasmid biology start with replication, and why plasmid classification schemes are built around replication systems rather than around the genes that make plasmids interesting.

Lloyd and Thomas organise their primer on plasmid logic in exactly this order: first how the element copies itself, then how it is inherited, then what it does for its host. The sequence reflects priority. A plasmid that cannot solve the first two problems never gets the chance to be useful.

## Initiating replication

A plasmid origin is a stretch of DNA at which the host's replication machinery can be recruited. Most plasmids encode an initiator protein that binds repeated sequences at or near the origin and opens the duplex, after which host helicase, primase and polymerase do the work of synthesis. The plasmid supplies the decision; the host supplies the labour.

Different plasmid families organise this differently. Some rely entirely on a protein initiator binding iterated sites. Others control initiation through small RNA molecules that determine whether a primer can be made. A third mode, used by many small plasmids, replicates one strand at a time through a rolling mechanism in which a nick is extended around the circle.

## Controlling copy number

Left unchecked, replication would run away: more copies would make more initiator, which would make still more copies. Every plasmid therefore has negative feedback, and the general design is always the same. The plasmid produces an inhibitory molecule in proportion to its own concentration, and that molecule suppresses further initiation.

The inhibitor takes different forms.

- **Antisense RNA.** A small RNA transcribed from the plasmid pairs with the transcript needed to make a primer or an initiator, blocking its use. More plasmid copies means more antisense RNA, which means fewer initiations.
- **Iteron titration.** Extra copies of the origin's repeated binding sites soak up free initiator protein, so the effective concentration of available initiator falls as copy number rises.
- **Protein repressors.** Some plasmids simply repress transcription of their own initiator gene.

Because the set point of this feedback loop is a property of the plasmid, copy number is heritable and reproducible. It also explains incompatibility: two plasmids using the same inhibitor are counted together by the control system, so neither is maintained reliably when both are present.

## Getting into both daughter cells

Replication alone is not inheritance. Copies must be present in both halves of a dividing cell, and here the strategies diverge sharply by copy number.

### High-copy plasmids and chance

A plasmid present in fifty copies is distributed between daughters by the same statistics that distribute any abundant particle. The probability that all fifty end up on one side of the septum is vanishingly small, so random partition is good enough and no dedicated machinery is needed.

### Low-copy plasmids and active partition

A plasmid present in one or two copies cannot leave inheritance to chance; random segregation would lose it frequently. Such plasmids carry partition loci comprising a centromere-like DNA site, a protein that binds it and a motor protein that moves the resulting complex. Copies are positioned on opposite sides of the midcell before division.

The logic closely parallels chromosome segregation. Reviews of bacterial chromosome organisation, including the account by Dame, Rashid and Grainger, describe related systems acting on chromosomal origin regions, and the family resemblance between chromosomal and plasmid partition machinery is a well-recognised feature of bacterial genetics.

## Multimers and why they matter

Recombination between plasmid copies can fuse them into a multimer: two or three plasmid units joined as one larger circle. A multimer occupies several units of copy number but behaves as a single molecule at segregation, which effectively reduces the number of independent copies available to be inherited. Plasmids therefore carry site-specific recombination systems that resolve multimers back into monomers, and the same problem and solution appear on the chromosome.

## Quantifying loss

Plasmid stability is measured, not assumed. The key quantity is the probability that a daughter cell is born without the plasmid, and it depends on copy number, on the presence of partition and resolution systems, and on how well replication keeps pace with growth.

Dewan and Uecker, writing for modellers, treat this loss probability together with fitness cost and transfer rate as the parameters that determine whether a plasmid persists in a population. Their framing makes clear why a plasmid can be mildly costly and still spread, and why a plasmid with poor segregation needs frequent transfer or a strong selective benefit to survive.

## Keeping cells honest

Some plasmids add a final layer: a toxin-antitoxin pair in which the toxin is stable and the antitoxin decays quickly. A daughter cell that fails to inherit the plasmid loses its supply of antitoxin while the toxin persists, and it dies or stops growing. This does not improve segregation; it removes the evidence of failure. Such modules are described further in [what bacterial plasmids carry](/bacteriology/plasmids/what-plasmids-carry/).

## Summary

Plasmid replication starts at a plasmid-encoded origin using host machinery, under negative feedback that sets a characteristic copy number and explains incompatibility between related plasmids. High-copy plasmids are inherited by chance; low-copy plasmids use partition systems resembling those acting on chromosomal origins, and both need multimer resolution. Loss rate, cost and transfer rate together decide persistence. The structural picture is in [the chapter overview](/bacteriology/plasmids/).
