# v0.1.0 · An independent test of Claude Conjecture #264

Wagner Santos · [@by-wagner](https://github.com/by-wagner)

I tested one prediction from Anthropic’s Claude Conjecture #264 in 4,952 public phage genomes from RefSeq release 238. I excluded 1,113 genomes with a possible protective partner. All 45 candidate carriers of PF24579 had zero copies of CCWGG, compared with 283 of 3,794 noncarriers. Under the rule I set in advance, a genome counts as depleted if it has at most 10% of the expected copies. All 45 candidates and 692 of 3,794 noncarriers met that threshold. Only two groups contained a candidate and a close relative without the marker. Both relatives also had zero copies. These comparisons leave open how much shared ancestry explains and whether the predicted enzyme cuts CCWGG.

I recorded the protocol in Git before analyzing the genomes. This test covers one protein family, and some genomes may also appear in the original study. The project has not undergone external peer review.

The archive includes the study protocol, frozen configuration, Python source and tests, dependency lockfile, per-genome results, matched pairs, similarity links, figure and checksums. Raw archives and intermediate checkpoints are excluded.

See the [report](README.md), [verification guide](docs/reproducibility.md), [limitations](docs/limitations.md) and [original conjecture](https://conjectures.claude.com/genome-gazing/264).
