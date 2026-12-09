---
{
 "title": "Plasmids in Bacteria: Structure and Spread",
 "h1": "Plasmids: Accessory DNA Elements of Bacteria",
 "description": "Plasmids explained: small replicons separate from the chromosome, how they copy and partition themselves, what genes they carry and how they move between cells.",
 "lead": "A plasmid is a piece of DNA that replicates on its own terms inside a bacterium, carrying genes the cell can live without but often benefits from. This chapter explains how plasmids persist, what they carry, and how they spread.",
 "updated": "2026-12-07",
 "caption": "Original schematic showing plasmids alongside the chromosome in one cell (upper left), a generic plasmid map with its functional regions (right), and transfer of a plasmid from a donor to a recipient cell (lower left). Not to scale.",
 "structures": [
  {"name": "Chromosome", "note": "the essential genome, drawn for comparison with the much smaller plasmids"},
  {"name": "Low-copy plasmid", "note": "a large plasmid present in one or two copies, which needs an active partition system"},
  {"name": "High-copy plasmids", "note": "small plasmids present in many copies, usually distributed to daughter cells at random"},
  {"name": "Origin of replication", "note": "the site at which plasmid copying starts; it defines the plasmid as a replicon"},
  {"name": "Replication gene", "note": "encodes the initiator protein that acts at the plasmid's own origin"},
  {"name": "Partition locus", "note": "DNA sites plus proteins that actively position plasmid copies before division"},
  {"name": "Transfer region", "note": "the cluster of genes that builds the conjugation machinery in self-transmissible plasmids"},
  {"name": "Accessory gene cassette", "note": "the cargo, such as an antibiotic resistance or virulence gene"},
  {"name": "Toxin-antitoxin module", "note": "a pair of genes that penalises cells which lose the plasmid"},
  {"name": "Conjugative pilus", "note": "the appendage that brings donor and recipient together for transfer"},
  {"name": "Donor cell", "note": "the plasmid-carrying cell initiating transfer"},
  {"name": "Recipient cell", "note": "the cell receiving a copy of the plasmid"}
 ],
 "sources": ["lloyd-plasmids", "dewan-plasmids", "baron-structure", "dame-chromosome"]
}
---
## What a plasmid is

A plasmid is a DNA molecule that replicates independently of the chromosome inside a bacterial cell. Most plasmids are small circles of double-stranded DNA, although linear plasmids exist. The defining feature is not shape or size but autonomy: a plasmid carries its own origin of replication and is therefore a replicon in its own right.

Plasmids are not essential. A bacterium can usually be cured of a plasmid and carry on growing, which is exactly what distinguishes a plasmid from a small second chromosome. Lloyd and Thomas, introducing the logic of bacterial plasmids, frame the whole subject in these terms: a plasmid is an accessory element that must earn its keep by providing something useful often enough to offset the cost of carrying it.

Plasmids are also not universal. Many bacteria carry none, many carry several, and plasmid content varies between strains of the same species. Any statement that bacteria have plasmids should be read as many bacteria do.

## Three problems every plasmid must solve

Thinking of a plasmid as a small replicon with its own interests makes its biology easy to organise. It has to do three things.

- **Replicate.** It must be copied at least as fast as the host divides, or it will be diluted out of the population.
- **Be inherited.** Copies must end up in daughter cells. Large plasmids present in one or two copies cannot rely on chance and carry active partition systems; small plasmids present in dozens of copies can afford random distribution.
- **Persist in the population.** Carrying DNA costs resources, so a plasmid that offers no benefit tends to be lost. Plasmids counter this by carrying useful genes, by moving into new hosts, or by punishing cells that lose them.

Dewan and Uecker, writing an introduction to plasmid biology for modellers, set out these same ingredients as the quantities any description of plasmid dynamics needs: copy number, replication control, loss on segregation, fitness cost, host range and transfer rate.

## Copy number and its control

Copy number is the number of plasmid molecules per cell, and it is a property of the plasmid rather than of the host. Low-copy plasmids tend to be large and tightly controlled; high-copy plasmids tend to be small and more loosely regulated. Control works by negative feedback, in which a plasmid-encoded molecule reports how many copies already exist and suppresses further initiation accordingly.

Two consequences follow. Plasmids sharing the same replication control cannot be kept stably in one cell, because the control system cannot tell them apart; this is the basis of plasmid incompatibility groups. And copy number sets gene dosage, which is why laboratory vectors are deliberately chosen as high-copy or low-copy depending on the task.

## What plasmids carry

Plasmid cargo is varied, and this is where their practical importance lies.

- **Antibiotic resistance genes,** often several on one element, sometimes assembled into cassettes that can move again.
- **Virulence genes,** including toxins, adhesins and secretion systems, in several important pathogens.
- **Metabolic genes** that let a cell use unusual carbon sources or tolerate heavy metals.
- **Genes for making bacteriocins,** proteins that kill competing bacteria.
- **Transfer genes,** which serve the plasmid itself rather than the host.

Some plasmids also carry toxin-antitoxin pairs. The toxin is stable and the antitoxin short-lived, so a cell that loses the plasmid loses its protection and dies or stops growing. The plasmid survives not by being useful but by making its loss expensive.

## Moving between cells

Plasmid spread is the reason plasmids matter far beyond the cell that happens to hold one. Self-transmissible plasmids carry a cluster of transfer genes that build a conjugation apparatus, including an appendage that contacts a recipient. One strand of the plasmid is then transferred into the recipient and copied there. Smaller mobilisable plasmids lack the full apparatus but can hitch a ride on one built by another element.

Because conjugation can cross species boundaries, a resistance gene that appears in one organism can turn up in a quite different one. This is the mechanism behind much of the rapid spread of antibiotic resistance, and it is the main reason plasmid biology is taught in clinical as well as basic microbiology courses.

## Plasmids and the chromosome

Plasmids and chromosomes share machinery and often share mechanisms. Both depend on the host's polymerases, both need their products untangled after replication, and both must be positioned so that division does not cut across them. Reviews of bacterial chromosome organisation, discussed further in [the nucleoid chapter](/bacteriology/nucleoid-and-chromosome/) and summarised by Dame, Rashid and Grainger, describe partition and positioning systems whose logic closely parallels that of plasmid partition. Structural overviews of the bacterial cell, including Salton and Kim's chapter in Baron's Medical Microbiology, list plasmids alongside the nucleoid precisely because the two are physically intermingled in the cytoplasm.

The five articles below define the plasmid as a replicon, explain replication and copy number control, survey the genes plasmids carry, describe conjugative transfer, and look at plasmids as both a clinical problem and a laboratory tool.
