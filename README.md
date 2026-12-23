# An independent test of Claude Conjecture #264

**Wagner Santos** · [@by-wagner](https://github.com/by-wagner) · Version 0.1.0

**All 45 candidate carriers had zero copies of the predicted DNA sequence. So did both matched noncarriers.** Only two groups of close relatives provided a comparison. The role of shared ancestry remains unresolved.

How could a virus carry a DNA-cutting enzyme without cutting its own DNA? [Claude Conjecture #264, version 2](https://conjectures.claude.com/c/264), published by Anthropic, suggests one possibility. Some bacteriophages (viruses that infect bacteria) may lack the short sequence the enzyme cuts. I tested that prediction for one protein family, PF24579.

The proposed sequence for this family is **CCWGG**. W stands for A or T. **Depletion** means at most 10% of the expected copies. **Absence** means exactly zero copies. I classified a genome as a candidate carrier if I found a match to the protein family and no sign of the usual protective enzyme. In the comparison group, I detected neither.

![All 45 candidates had zero copies, compared with 283 of 3,794 noncarriers. Both matched pairs tied at zero.](docs/results.png)

To estimate how many copies to expect by chance, I used a first-order Markov model. It uses genome length, individual DNA letter frequencies and how often each letter follows another. This accounts for both the share of G and C letters and biases in adjacent pairs that could make a sequence rare on their own.

## What the counts show

Of 19,641 RefSeq viral sequence records, 4,952 met the phage and annotation criteria. I excluded 1,113 genomes with a possible protective enzyme. That left 45 candidate carriers and 3,794 noncarriers.

| Sequence | Depleted among carriers | Depleted among noncarriers |
| --- | ---: | ---: |
| **CCWGG, proposed target** | **45/45 (100%)** | **692/3,794 (18.24%)** |
| CATG | 0/45 | 15/3,794 (0.40%) |
| CCGG | 0/45 | 174/3,794 (4.59%) |
| GATC | 0/45 | 671/3,794 (17.69%) |

All 45 candidates had **zero** CCWGG copies. The model expected about 160 to 192 copies per candidate. Among noncarriers, 283 of 3,794 (7.46%) had zero copies. Another 409 noncarriers had some copies but still met the depletion threshold. That brings the total to 692. I counted the three other sequences for comparison.

## How many groups provided a comparison?

At the primary cutoff of 85% average nucleotide identity with at least 70% coverage of both genomes, 45 candidate carriers fell into **three groups**. In the largest group, 34 candidates shared just one eligible noncarrier. To avoid counting that same relative 34 times, I took the closest eligible pair from each group.

| Candidate carriers in group | Eligible noncarriers in group | Result for the closest pair |
| ---: | ---: | --- |
| 34 | 1 | Both genomes had zero copies |
| 10 | 1 | Both genomes had zero copies |
| 1 | 0 | No comparison available |

The observed paired difference was **0 percentage points**. Both pairs tied. Swapping the carrier label within either pair cannot change the result. The [protocol](docs/preregistration.md) describes this as no directional information. The software omits the p-value as uninformative. Two ties cannot establish that the groups are equivalent or that the missing site was inherited.

| Minimum identity | All groups | Groups with carriers | Matched pairs | Pairs with different outcomes |
| ---: | ---: | ---: | ---: | ---: |
| 85% (primary) | 1,366 | 3 | 2 | 0 |
| 90% | 1,470 | 3 | 2 | 0 |
| 95% | 2,036 | 4 | 2 | 0 |

Raising the similarity cutoff to 90% and then 95% selected the same two pairs each time.

## Scope and advance decisions

The [source page](https://conjectures.claude.com/data/c/264/v2/page.json) describes a main dataset of mostly metagenomic contigs, fragments assembled from environmental samples. In a separate GenBank comparison, all 40 carrier groups across multiple families met the depletion threshold. Some copies could remain under that definition. The page gives no accession list for those fragments or groups.

I used a different matching method and tested one identifiable protein family. The samples may overlap with Anthropic's. This independent analysis cannot reproduce the original five-family headline or the exact 40-group comparison.

- **Set in advance.** Commit `7738467` records the [protocol](docs/preregistration.md) and [thresholds](config/study.toml) before the first analysis of the real records. This is a local Git record without external registration.
- **After seeing the counts.** Group sizes, expected-count ranges, and the export of group identifiers at each cutoff provide descriptive detail. No threshold changed. No other family was substituted.
- **Still unknown.** Protein-family membership cannot establish what the enzyme cuts or the order in which the gene and site loss appeared. See [limitations](docs/limitations.md) and [literature and original conjecture citation](docs/literature.md).

## Inspect the results

- [Study summary](results/summary.json) contains exclusions, counts, matched effects and sensitivity checks.
- [Matched pairs](results/pairs.tsv) lists both members, similarity, coverage and measurements at each cutoff. The six rows represent two distinct pairs.
- [Similarity links](results/links.tsv.gz) contains all 22,950 qualifying links exported from the saved comparison checkpoint during review. See [how to check the grouping and rerun](docs/reproducibility.md).
- [All 4,952 genomes](results/genomes.tsv.gz) is a compressed, tab-separated table. It includes status, group membership, topology, sequence length, protein count and the four site measurements. `NA` means unavailable. The primary group column is `group`.

## Reproduce the analysis

Use Python 3.13, [uv](https://docs.astral.sh/uv/), and curl from the project root. The first run fetches about 1.16 GB of compressed [RefSeq release 238](https://ftp.ncbi.nlm.nih.gov/refseq/release/viral/) and [Pfam 38.2](https://ftp.ebi.ac.uk/pub/databases/Pfam/releases/Pfam38.2/) archives. Raw files and intermediate checkpoints stay out of Git.

```sh
uv sync --locked --python 3.13 --no-build
PYTHONPATH=src .venv/bin/python -m tests
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
.venv/bin/mypy --strict src tests
PYTHONPATH=src .venv/bin/python -m conjecture264
```

Run the same final command to resume. Completed annotation and protein work is reused. Genome comparisons checkpoint every 500 records. Each run verifies the archives against the frozen checksums before analysis. The NCBI release directory changes over time. If it advances, supply the matching release 238 files under `data/raw/`. Do not change checksums to accept a different release.

The first [software control](tests/test_controls.py) uses known counts. With 100 copies expected, 10 qualifies as depleted and 11 does not. Real noncarriers can lack the site, so requiring every noncarrier to retain it would rule out one of the explanations the study set out to test.

The test command finds methods named `should_*` and fails if it finds zero tests. It checks every label swap for each generated small example and compares a resumed run with a clean one. [Citation metadata](CITATION.cff) credits this computational analysis separately from the hypothesis.

## Credit and reuse

Wagner Santos. *An independent computational test of Claude Conjecture 264 in RefSeq bacteriophages*. Version 0.1.0. Please cite [the original hypothesis](docs/literature.md) separately. This is an independent software project. It has not undergone external peer review.

The [MIT license](LICENSE) applies to the code and tests. Original study prose and figures are licensed under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). These grants do not cover third-party materials. The release omits raw archives. See the [source credits](docs/literature.md) for the underlying resources.
