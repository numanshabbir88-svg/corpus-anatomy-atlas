---
{
 "slug": "chemotaxis-and-directed-movement",
 "title": "Chemotaxis and Directed Movement",
 "h1": "Chemotaxis: How Bacteria Steer Towards What They Need",
 "description": "How bacteria sense gradients and bias their swimming: receptor arrays, the run and tumble strategy, signalling to the motor, and sensory adaptation.",
 "angle": "Function and behaviour",
 "objective": "Explain how bacteria detect chemical gradients and bias flagellar rotation to move towards attractants and away from repellents.",
 "updated": "2026-12-07",
 "sources": ["baron-structure", "young-shape", "cooper-membranes"]
}
---
## The problem with steering at small scale

A bacterium cannot swim up a gradient the way an animal walks towards a smell. It is too small to detect a difference in concentration between its front and its back: random fluctuations in the number of molecules arriving at each end swamp any real difference across a body a couple of micrometres long. It is also unable to hold a straight course, because collisions with water molecules knock it off line within seconds.

What a bacterium can do is compare the present with the recent past. If conditions are improving, keep going; if they are not, try a new direction. That strategy, executed with a reversible motor, is bacterial chemotaxis.

## Run and tumble

The best-studied version of the behaviour belongs to cells with flagella distributed over the surface.

- **During a run,** the filaments rotate in the same sense, twist into a single bundle and drive the cell forward in a roughly straight line for a second or two.
- **During a tumble,** the motors reverse, the bundle comes apart, and the cell spins in place for a fraction of a second, emerging pointing in a new and essentially random direction.

Movement is therefore a random walk. The trick is that the walk is weighted: when the cell happens to be heading towards something attractive, tumbles are suppressed and runs last longer. Over many cycles, the population drifts up the gradient even though no individual cell ever steers.

Cells with a single polar flagellum achieve the same result differently, by reversing or by flicking the filament to reorient, but the logic of biasing run length is the same.

## Sensing the environment

Detection is handled by receptors in the plasma membrane, present in large clustered arrays, usually at a pole of the cell. Each receptor type responds to particular small molecules, and the array as a whole reports on sugars, amino acids, oxygen and other conditions.

Clustering is not incidental. An array of coupled receptors amplifies small changes in occupancy into a large change in output, which is how a cell achieves sensitivity to concentration changes of a few per cent. Cooper's account of cell membranes describes the membrane as the surface at which a cell senses and responds to its surroundings, and these arrays are a particularly elegant example.

## Signalling to the motor

Information travels from receptor to motor by a short phosphorylation relay.

A kinase associated with the receptor array is active when occupancy of attractant receptors falls, and it transfers a phosphate to a small diffusible messenger protein. The phosphorylated messenger diffuses through the cytoplasm, binds the switch complex on the cytoplasmic ring of the flagellar motor, and increases the probability of reversal. A phosphatase removes the phosphate, so the signal decays quickly.

Two features make this work.

- **It is fast.** The messenger is small and the cytoplasm is short, so a change at the receptor reaches the motor in a fraction of a second.
- **It is probabilistic.** The system does not command a reversal; it changes the likelihood of one. The cell's behaviour is statistical, and so is its navigation.

## Adaptation: measuring change rather than level

If the system only reported absolute concentration, a cell sitting in a uniformly rich environment would run forever and a cell in uniformly poor conditions would tumble forever. Neither is useful. The sensory system therefore adapts: after a step change in conditions, the output returns to its baseline over seconds, even though the stimulus persists.

Adaptation is achieved by covalent modification of the receptors. Methyl groups are added and removed by dedicated enzymes, and the level of methylation sets the receptor's sensitivity, offsetting the current conditions. The result is that the cell responds to the time derivative of concentration rather than its value, which is exactly what a run-and-tumble strategy needs.

This also gives the cell a short memory, on the order of a few seconds, which is the window over which it compares present with past.

## Other tactic behaviours

The same machinery is used to respond to more than chemicals.

- **Oxygen.** Many bacteria position themselves at a preferred oxygen concentration, neither fully aerobic nor anaerobic.
- **Light.** Photosynthetic bacteria move in response to light intensity and wavelength.
- **Temperature and osmolarity** also feed into the system through the same receptor arrays.

## Why it is worth the investment

Chemotaxis costs a cell a sensory system, a signalling relay and a reversible motor, which is a substantial outlay. The payoff is reaching nutrients before competitors and leaving harmful conditions. Young's review of the selective value of bacterial shape makes the general argument that traits affecting how a cell interacts with its physical environment are under real selection rather than being incidental, and motility with tactic control is a strong example: a non-motile cell in a patchy environment depends on what diffuses to it.

Structural accounts of the bacterial cell such as Salton and Kim's chapter in Baron's Medical Microbiology treat flagella and their sensory control together for this reason. Rotation without steering would be of limited use, and the motor's reversibility exists to serve the sensory system, as described in [how the flagellar motor works](/bacteriology/flagella-and-motility/how-the-flagellar-motor-works/).

## Summary

Bacteria are too small to detect a gradient across their own length, so they compare conditions over the past few seconds and bias the length of straight runs accordingly. Receptor arrays in the membrane feed a phosphorylation relay that changes the probability of motor reversal, and receptor methylation resets sensitivity so the system responds to change rather than level. The same machinery handles responses to oxygen, light and other conditions. For the arrangements that shape this behaviour, see [flagellar arrangements and other motility](/bacteriology/flagella-and-motility/flagellar-arrangements-and-other-motility/).
