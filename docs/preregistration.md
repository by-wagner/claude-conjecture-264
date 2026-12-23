# Study protocol · December 22, 2026

**Question.** Within related groups of complete bacteriophage genomes, how often is CCWGG depleted in a PF24579 carrier compared with a matched noncarrier?

The first Git commit containing this file and [study.toml](../config/study.toml) fixes the rules before examining real matches, sequences or counts. Download size, checksums, reference metadata, synthetic tests and the published claims were known. This is a local time-stamped plan. It has no external registration. Log deviations separately and keep the original commit available.

## Cohort and exposure

- Use the National Center for Biotechnology Information (NCBI) viral Reference Sequence (RefSeq) release 238. Stream compressed genomic and protein FASTA, the text format for named sequences. Join protein identifiers to genomes through the matching GenBank flat file. Verify each archive against the release manifest before processing.
- Retain records annotated as DNA in the Caudoviricetes class whose organism name contains "phage" and whose description contains "complete genome" (case insensitive). Require a single unambiguous A/C/G/T sequence and at least one annotated protein with an identifier. Count exclusions. This conservative screen can miss phages with other names, incomplete annotations or ambiguous bases.
- Use Pfam-A 38.2 family profiles and their curator-defined gathering thresholds for both protein and domain scores. A profile represents the sequence patterns of a protein family. The primary marker is PF24579. A match is a prediction. The original page assigns no reproducible identifiers to the other four recurring families. Similar protein structure alone cannot assign a recognition site. No expansion using outcome data.
- Flag possible protective partners anywhere on the same genome using PF00145, PF01555, PF02086 or PF02384. Exclude flagged genomes from **both** primary arms and retain them in the descriptive table. The screen may exclude unrelated methyltransferases and miss true partners. "Solitary candidate" means no detected partner under this screen.
- Define a carrier by at least one PF24579 hit and a noncarrier by none. Require the protein identifiers used for classification to be present in the protein archive. Exclude incomplete mappings. Never use motif counts to choose carrier status.

## Measurements

Count each start once, including overlaps. Wrap only annotated circular sequences. CCWGG combines the two words with A or T at W. All four motifs are reverse-complement symmetric as sets. Use one strand to avoid double counting.

The primary null model is a first-order Markov chain. Estimate the first letter's frequency from the genome and each next letter's probability from adjacent pairs in that genome. Multiply these probabilities by the number of valid starts. For example, the probability of ABC is P(A) × P(B given A) × P(C given B). Sum the two expected counts for CCWGG. This controls for base composition and adjacent-letter biases. It cannot capture all effects of coding constraints or longer patterns.

Record observed, expected, ratio, complete absence and depletion (ratio ≤ 0.10) separately. A zero expectation has no ratio. Require at least 10 expected target occurrences for inference so a single observation can still meet the cutoff. Report other sites as descriptive comparisons only.

## Primary analysis

1. Compare eligible genomes using PySkani 0.3.0. Use its estimated average nucleotide identity, the fraction of aligned letters that match. Use genome sketch compression 30, marker compression 200, screening 0.80 and no learned adjustment. A sketch is a compact sequence summary. Require identity ≥ 85% and coverage ≥ 70% of **each** genome. These are study choices. The catalog's separate 70% held-out and 80% close-pair rules describe different comparisons.
2. Form groups by connecting genomes that meet both cutoffs, including transitive links. In each group with a directly linked carrier and noncarrier choose **one** direct pair. Prefer highest identity, then highest minimum coverage, then ascending carrier and noncarrier identifiers. Select pairs without inspecting depletion. Apply the expected-count requirement to the selected pair afterward. Do not replace failed pairs.
3. For N retained pairs, let b count carrier-only depletion and c control-only depletion. Estimate the paired difference (b − c) / N, retaining ties in N. Report all four cells. Every group has equal weight.
4. Swap labels independently within each pair under the no-association assumption. Compute the exact two-sided probability by doubling the smaller binomial tail with b + c trials and probability 1/2, capped at 1. This counts the same swaps as exhaustive enumeration without generating every arrangement. Use α = 0.05 for this single primary test. Report the sign and magnitude. No matched pairs means no estimate. All ties mean no directional information. Fewer than six discordant pairs cannot reach this threshold. A larger probability does not establish equivalence.
5. Repeat grouping and pairing at 90% and 95% identity as descriptive sensitivity checks. Report unrestricted rates, excluded counts and other motifs. No extra confirmatory claims. Report even an empty or contrary result.

Relatedness can persist within and across groups. The test assumes interchangeable labels under the null and independent groups. It cannot infer whether site loss preceded gene acquisition, demonstrate cutting activity, or establish causation. A missing connection in the sketch search can split a lineage.

## Outcome-independent software checks

Use synthetic ratios including exactly 10/100 and 11/100, noncarriers with depletion, uninformative groups, a matched example with six directional pairs plus two ties, and small enumerated permutations. Software correctness never depends on observing an association in real data.

See [prior literature](literature.md) for the sources and evidence limits.
