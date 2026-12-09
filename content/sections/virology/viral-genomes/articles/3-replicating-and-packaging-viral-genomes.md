---
{
 "slug": "replicating-and-packaging-viral-genomes",
 "title": "How Viral Genomes Are Replicated and Packaged",
 "h1": "Replicating and Packaging Viral Genomes: Templates, Signals and Motors",
 "description": "How viruses copy their genomes and load them into particles: replication compartments, packaging signals, genome-sensing by the host and portal motors.",
 "angle": "Functions and processes",
 "objective": "Outline how different genome types are replicated, how the correct nucleic acid is selected for packaging, and how genomes enter capsids.",
 "updated": "2026-12-07",
 "sources": ["gelderblom-virus", "baron-structure", "lefkowitz-ictv"]
}
---
## Two problems every virus must solve

Making new virions requires solving two problems: copying the genome many times, and loading exactly the right nucleic acid into each new particle. A cell is full of host DNA and RNA, so packaging the correct molecule is not trivial. This article follows both processes across the genome types charted in the [chapter diagram](/virology/viral-genomes/).

## Where replication happens

Location follows from what the genome needs.

- **Most DNA viruses** replicate in the nucleus, where host DNA polymerases, transcription machinery and nucleotide pools are available.
- **Poxviruses** replicate in the cytoplasm using their own enzymes, and build dedicated cytoplasmic factories.
- **Most RNA viruses** replicate in the cytoplasm, because they do not need nuclear machinery. Influenza is a notable exception: it replicates in the nucleus, where it steals short capped fragments from host messenger RNAs to prime its own transcripts.

### Replication compartments

Many positive-sense RNA viruses rebuild host membranes into replication organelles: invaginations, vesicles or double-membrane structures in which replication takes place. These compartments concentrate the components of replication and hide double-stranded RNA intermediates from host sensors that would otherwise trigger an interferon response.

## Copying each genome type

- **Double-stranded DNA** is copied semi-conservatively, much like host DNA, using host or viral DNA polymerase.
- **Single-stranded DNA** is first converted to a double-stranded intermediate, which then serves as the template.
- **Positive-sense RNA** is copied into a negative-sense template, which is then used to make many new positive strands. The negative strand is made in far smaller amounts, so positive strands greatly outnumber it.
- **Negative-sense RNA** is copied into positive-sense antigenomes, which in turn template new negative-sense genomes. The same viral polymerase both transcribes messenger RNAs and replicates the genome, switching modes.
- **Double-stranded RNA** segments are copied within the core, with new positive strands used both as messenger RNA and as templates for making the complementary strand inside assembling particles.
- **Reverse-transcribing genomes** are copied into DNA by reverse transcriptase, an error-prone enzyme whose lack of proofreading contributes to the rapid evolution of HIV.

## Selecting the right nucleic acid

A new capsid must enclose the viral genome, not a random host molecule. Viruses use **packaging signals**: specific sequences or folded structures in the nucleic acid that are recognized by capsid or nucleocapsid proteins.

Retroviruses use a signal near one end of their RNA, and particles lacking it package host RNA instead and are non-infectious. Segmented viruses face a harder version of the problem, needing one of each segment; influenza appears to use segment-specific signals so that a complete set is gathered, rather than relying on chance.

## Two routes into the particle

### Co-assembly

In many viruses, capsid or nucleoprotein subunits bind the genome and the particle forms around it. Helical nucleocapsids are built this way: protein subunits add along the nucleic acid, so the length of the finished nucleocapsid is set by the length of the genome.

### Packaging into a preformed shell

Other viruses, including many double-stranded DNA bacteriophages and the herpesviruses, first build an empty shell, then pump the genome into it through a specialized vertex called a portal. The motor that does this uses ATP and generates substantial force, because DNA must be compressed to near-crystalline density inside the capsid. The pressure stored in that packed DNA helps drive the genome out again when the virus next infects a cell.

## Errors, defective particles and recombination

Replication is not perfect, and its imperfections matter:

- **Mutation.** RNA polymerases and reverse transcriptase lack proofreading, so RNA viruses and retroviruses mutate rapidly.
- **Defective interfering particles.** Shortened genomes that retain packaging signals but have lost essential genes are packaged efficiently and compete with full-length genomes, reducing yield.
- **Recombination.** Polymerases can switch templates mid-synthesis, joining sequences from two genomes. This is distinct from reassortment, which exchanges whole segments.

## Why it matters for treatment

Genome replication is the most heavily targeted step in antiviral therapy. Nucleoside and nucleotide analogues are incorporated by viral polymerases and stop chain extension; non-nucleoside inhibitors bind the polymerase elsewhere; and integrase and protease inhibitors block neighbouring steps in retroviral replication. Selectivity depends on viral enzymes differing enough from host enzymes, which is why viruses relying heavily on host machinery are harder to target.

## Summary

Viruses replicate in the nucleus or in cytoplasmic compartments according to what their genome requires, copy it through templates specific to each genome type, select it for packaging using signals, and either assemble around it or pump it into a preformed shell. These steps are the main targets of antiviral drugs.
