# How to interpret the result

## What the design measures

The unit of comparison is one matched pair per connected group. All genomes in a group are connected by qualifying similarity links, possibly through intermediate genomes. The two members of the selected pair must themselves have a direct link.

The 45 carriers are concentrated in three groups. The cases available for the within-group test are consequently much fewer than the count of genomes. Both comparisons tied. For a two-sided exact test at 5%, even five pairs with different outcomes all pointing in one direction would give 2/32 = 0.0625. Six is the minimum at which significance is possible. This is a limit of the test, not a target sample size.

The original conjecture discusses hundreds of inferred gene acquisitions. Our comparisons do not identify acquisition events. Neither the observed ties nor the large descriptive difference can establish whether depletion preceded or followed acquisition. A branching evolutionary history, host effects and changes in other genes could influence both traits.

## Measurement limits

- The cohort includes complete, unambiguous sequences with phage names and the specified taxonomic annotation. RefSeq is a selected collection. Closely related isolates in GenBank may be absent.
- Only PF24579 has a usable family identifier for the primary comparison on the cited page. A protein family match predicts homology, or common ancestry of the proteins. The assignment of CCWGG comes from the conjecture. Direct evidence of cutting would require biochemical measurements.
- The protective-partner screen looks for four broad DNA methyltransferase families across each genome. It may exclude unrelated enzymes, and a divergent or unannotated partner could go undetected. The `possible_partner` category includes every flagged record, whether or not the PF24579 marker occurs.
- Average nucleotide identity is an estimate. The sketch search can miss links, particularly for short genomes. The identity checks reuse the same data. Grouping reduces the weight of overrepresented lineages but cannot guarantee independent groups or interchangeable labels.
- The sequence model uses adjacent pairs. Coding constraints, longer patterns and the bacterial host's own restriction systems can also influence site counts.

## Verification notes

The three malformed structured-comment warnings in the RefSeq annotation pass concerned assembly method, sequencing technology and coverage. The inclusion rule uses none of those comment fields. All selected protein identifiers mapped to the protein archive, and all 4,952 retained records mapped to the genomic archive.

All four source files matched their publishers' checksums. During one-off checks on the same records, overlapping regular-expression matches agreed with all 19,808 observed counts. Direct tallies of adjacent pairs agreed with the target expectations for the 45 carriers and both matched noncarriers. The repository does not include those one-off counting routines.

A fresh export of code commit `0cf2872` reproduced all three result files byte for byte in 126 seconds. This run reused the same verified archives and Python environment and started with no intermediate checkpoints. It checks computational repeatability on one machine.

During the subsequent internal review, a separate traversal of the 22,950 saved links recovered every group label at all three identity cutoffs and the same selected pairs. This checks the grouping and matching given the saved links. It does not independently measure genome similarity. The supplemental link table and figure were prepared after the analysis.
