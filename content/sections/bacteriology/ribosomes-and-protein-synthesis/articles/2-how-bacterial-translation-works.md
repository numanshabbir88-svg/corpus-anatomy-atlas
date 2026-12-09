---
{
 "slug": "how-bacterial-translation-works",
 "title": "How Bacterial Translation Works",
 "h1": "How Bacterial Translation Works: Initiation, Elongation and Termination",
 "description": "The bacterial translation cycle step by step: start site selection, the initiator tRNA, the elongation cycle, termination and ribosome recycling.",
 "angle": "Molecular mechanism",
 "objective": "Trace the bacterial translation cycle from start codon selection to ribosome recycling, naming the factors involved at each stage.",
 "updated": "2026-12-07",
 "sources": ["baron-structure", "dame-chromosome", "silhavy-envelope"]
}
---
## Three phases and a reset

Translation divides into initiation, elongation and termination, followed by recycling of the particle for the next message. Elongation is a repeating cycle and accounts for nearly all of the work; initiation is the step that is most tightly regulated, because it decides whether a message is read at all.

The whole process is fast. A bacterial ribosome adds amino acids at a rate measured in tens per second, so a protein of average length is finished in well under a minute.

## Initiation: finding the start

### The message, not the end of it

Eukaryotic ribosomes usually find a start site by binding the end of a message and scanning along it. Bacteria do not work that way, which is what allows one transcript to carry several genes. Instead, a short sequence a few bases upstream of the start codon pairs directly with a complementary stretch at one end of the 16S ribosomal RNA in the small subunit. This base pairing positions the start codon in the correct place.

The consequence is important. A ribosome can begin at an internal start site without ever visiting the beginning of the transcript, so the genes of an operon can each be translated independently from one message.

### The initiator tRNA and the factors

Bacterial translation begins with a special transfer RNA carrying a modified methionine, in which the amino group is blocked by a formyl group. The modification distinguishes the initiator from tRNAs used during elongation. It is removed from the finished protein afterwards, and the first residue itself is frequently trimmed off too.

Three initiation factors assist. One prevents the initiator tRNA from binding in the wrong position, one carries the initiator tRNA to the small subunit using GTP, and one helps verify the match before the large subunit joins. Once the 50S subunit docks, the particle is a 70S ribosome ready to elongate, with the initiator tRNA in the P site.

## Elongation: the repeating cycle

Each cycle adds one amino acid and has three parts.

- **Selection.** An elongation factor delivers an aminoacyl-tRNA to the A site. If the anticodon matches the codon, the ribosome changes shape in a way that triggers GTP hydrolysis and commits to the tRNA. A mismatch is rejected, mostly because the committing step is slow enough for an incorrect tRNA to fall out first. Accuracy is therefore a matter of timing.
- **Peptide bond formation.** The peptidyl transferase centre in the large subunit transfers the growing chain from the P-site tRNA onto the amino acid in the A site. The chemistry is catalysed by ribosomal RNA, not by a protein active site.
- **Translocation.** A second elongation factor, also using GTP, moves the ribosome one codon along the message. The tRNAs shift with it: the peptide-bearing tRNA from A to P, and the now-empty tRNA from P to E, from which it leaves.

The new chain grows into the exit tunnel. A chain of around thirty residues already extends beyond the tunnel's outer end, where folding and targeting factors wait.

## Termination and recycling

A stop codon has no corresponding transfer RNA. Instead, release factors recognise it and promote hydrolysis of the bond holding the finished chain to its tRNA, releasing the protein. A further factor assists their release, and a recycling factor working with an elongation factor then splits the ribosome into subunits and clears the message and tRNA. The subunits return to the pool and can initiate again.

## Quality control

Things go wrong often enough that bacteria carry dedicated remedies.

- **Stalled ribosomes** on a message with no stop codon are rescued by a specialised RNA that acts as both tRNA and message, adding a tag that marks the incomplete protein for degradation.
- **Mis-made proteins** are recognised by proteases and recycled.
- **Collisions** between ribosomes signal that something is wrong on a message and trigger responses that clear it.

## Coupling to transcription and export

Because there is no nuclear envelope, translation does not wait for transcription to finish. Ribosomes follow the polymerase along a gene, and the two machines influence each other. Reviews of bacterial chromosome organisation such as the account by Dame, Rashid and Grainger treat this coupling as inseparable from gene regulation, and some regulatory mechanisms depend on it directly, with the position of a ribosome on a leader sequence determining whether transcription continues.

Export is coupled too. Proteins destined for the envelope are recognised while still being synthesised and are delivered to translocation machinery in the membrane. Silhavy, Kahne and Walker describe this envelope-directed trafficking in their review of the bacterial cell envelope, and it is discussed in [protein targeting and export](/bacteriology/ribosomes-and-protein-synthesis/protein-targeting-and-export/).

## Why the details matter

Almost every step named above is a drug target. Start-site selection, tRNA selection in the A site, peptide bond formation, translocation and passage down the exit tunnel are each blocked by one antibiotic class or another, which is why the mechanism repays close attention; see [ribosome-targeting antibiotics](/bacteriology/ribosomes-and-protein-synthesis/ribosome-targeting-antibiotics/). The underlying architecture is described in [the bacterial 70S ribosome](/bacteriology/ribosomes-and-protein-synthesis/the-bacterial-ribosome/).

## Summary

Bacterial translation begins when a sequence upstream of the start codon pairs with the small subunit's ribosomal RNA, allowing internal start sites and polycistronic messages. A formylated initiator tRNA and three factors assemble the particle; elongation repeats selection, peptide bond formation and GTP-driven translocation; release factors terminate at a stop codon and the particle is recycled. Rescue systems handle stalling, and the whole process is coupled to transcription and, for envelope proteins, to export.
