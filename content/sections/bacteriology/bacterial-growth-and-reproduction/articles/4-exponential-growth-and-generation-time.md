---
{
 "slug": "exponential-growth-and-generation-time",
 "title": "Exponential Growth and Generation Time",
 "h1": "Doubling: Exponential Growth, Generation Time and the Batch Culture Curve",
 "description": "Why bacterial populations grow exponentially, what generation time means, why a closed culture passes through four phases, and how growth dilutes what lags.",
 "angle": "Population growth",
 "objective": "Describe exponential growth and generation time, and explain why a closed culture must leave exponential growth.",
 "updated": "2026-12-07",
 "sources": ["dewan-plasmids", "lloyd-plasmids", "baron-structure"]
}
---
## Doubling, not adding

Binary fission has an arithmetical consequence that shapes everything else about bacterial populations. Each cell that divides is replaced by two cells, both of which can divide. The population does not increase by a fixed amount per unit time; it multiplies by a fixed factor. Growth is exponential.

The practical effects are easy to underestimate. A population that doubles at a constant interval spends most of its history being small and then becomes large very quickly, so a culture can look unchanged for some time and then turn visibly turbid within an hour or two. The same geometry explains why a small initial contamination is not a small problem given time and a permissive medium.

## Generation time

The interval in which a population doubles is its generation time, and it is a property of the organism and the conditions together rather than of the organism alone. Rich media, favourable temperatures and adequate oxygen or its appropriate absence shorten it; poor media and marginal conditions lengthen it.

Two cautions matter. First, generation times vary enormously between species and conditions, so a figure quoted for one organism in one medium says little about another. Second, a measured generation time is a population average. Individual cells in the same culture do not divide at identical intervals, and the spread is real rather than measurement error.

## Why exponential growth cannot continue

In a closed vessel, growth has to stop. Nutrients are finite, waste accumulates, and in aerobic cultures dissolved oxygen is consumed faster than it can be replaced. The resulting curve has four recognisable parts, and each has a cause rather than merely a name.

- **Lag.** After transfer into fresh medium, cells adjust: they make the enzymes the new medium demands, repair damage and build up the machinery for growth. Cell number does not rise, but the cells are far from idle. Lag is shorter when the new medium resembles the old one.
- **Exponential.** Once adjusted, the population divides at a constant interval. Growth is balanced, meaning that mass, protein and DNA all increase in step, and the properties of the cells remain roughly constant.
- **Stationary.** When a resource runs out or waste reaches an inhibitory concentration, net increase stops. The plateau can conceal considerable activity: cells change their gene expression substantially, some continue to divide while others die, and in spore formers this is where sporulation begins, as described in [the endospores chapter](/bacteriology/endospores/).
- **Death.** Under prolonged starvation the number of viable cells falls. Total cell count may fall more slowly than viable count, because dead cells persist.

The curve is a property of the closed vessel, not of bacteria. A culture supplied continuously with fresh medium and drained at the same rate can be held in exponential growth indefinitely, at a growth rate set by how fast medium is supplied. That is the principle behind continuous culture, and it is the reason the four phases should be read as the behaviour of a batch rather than as a life cycle.

## Counting, and what a count means

Growth is measured either as the number of cells capable of forming colonies or as the total amount of cell material, and the two can diverge. In stationary and death phases they diverge sharply, because cells that are present and intact need not be able to grow. Any statement about how much a culture has grown therefore depends on what was counted, which is why the distinction between viable and total counts is drawn early in every practical course.

## Growth dilutes whatever does not keep up

One of the most useful ideas in bacterial genetics follows directly from exponential growth: anything in the cell that is not replicated at least as fast as the cell divides is diluted away. Lloyd and Thomas, setting out the logic of bacterial plasmids, treat this as the first constraint on any accessory element, since a plasmid that fails to keep pace is lost from the population regardless of what it carries.

Dewan and Uecker, introducing plasmid biology for modellers, make the same point quantitatively by listing the parameters a description of plasmid dynamics needs: growth rate, loss on segregation, the fitness cost of carriage and the rate of transfer between cells. Their framing shows how growth rate is not just a measure of how fast a culture fills a flask but a term in the fate of everything the cells carry. A costly element can persist if it is transferred often enough or if it provides a large enough benefit, and otherwise growth itself removes it. The elements concerned are described in [the plasmids chapter](/bacteriology/plasmids/).

## Growth rate and the state of the cell

A bacterium growing quickly is not the same cell as the same organism growing slowly. It is typically larger, it contains more ribosomes because more protein synthesis is needed per unit time, and it may carry partially replicated chromosomes with overlapping rounds of replication. Structural descriptions of the bacterial cell such as Salton and Kim's chapter in Baron's *Medical Microbiology* are necessarily descriptions of cells in some particular state, and growth rate is one of the main things that state depends on.

This is a point worth carrying into any reading of bacterial physiology. The ribosome content described in [bacterial ribosomes and protein synthesis](/bacteriology/ribosomes-and-protein-synthesis/) is not a constant of the organism, and neither is cell size. Both track growth rate, because both are investments that only pay at the rate the cell is actually growing. How that rate is set by the available nutrients is the subject of [the chromosome cycle during division](/bacteriology/bacterial-growth-and-reproduction/the-chromosome-cycle-during-division/) at the level of the genome, and of the chapter overview at a higher level.
