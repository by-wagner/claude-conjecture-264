# Evidence before the analysis

[Claude Conjecture 264, version 2](https://conjectures.claude.com/c/264) proposes that some bacteriophages carry a DNA-cutting enzyme and have few copies of its predicted target. A methyltransferase adds a chemical mark that may protect DNA. Enzyme activity and target specificity remain hypotheses.

The [source JSON](https://conjectures.claude.com/data/c/264/v2/page.json) reports 969 of 1,129 held-out lineages across five families at or below one tenth of expectation. The main data consist largely of assembled fragments from mixed environmental samples. No list of those records or of the 40 GenBank groups is supplied there. The selected RefSeq cohort may overlap with the original data. It is an independent analysis, with no guarantee of independent samples.

| Prior work | Relevance |
| --- | --- |
| [Sharp 1986](https://doi.org/10.1093/oxfordjournals.molbev.a040377), [Rocha et al. 2001](https://genome.cshlp.org/content/11/6/946), [Rusinov et al. 2018](https://doi.org/10.1186/s12864-018-5324-3) | Phages may avoid sites targeted by host bacteria. |
| [Shen et al. 2010](https://doi.org/10.1016/j.str.2010.03.009), [Ershova et al. 2012](https://doi.org/10.1093/nar/gks853) | The bacterial PacI example motivated the missing-site explanation. A distant protective gene can also explain an apparent solitary enzyme. |
| [Oliveira et al. 2014](https://doi.org/10.1093/nar/gku734) | A survey of 831 phages reported 12 solitary restriction enzymes. |
| [Rusinov et al. 2015](https://doi.org/10.1186/s12864-015-2288-4) | Loss of a restriction system may leave a persistent pattern in a genome. |
| [Liu et al. 2021, supplement page 3](https://doi.org/10.1371/journal.pbio.3001442.s001) | Two viruses of archaea lacked sites associated with their own predicted enzymes. At least one had a matching methyltransferase. |
| [Collins and Didelot 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5814097/) | Shared ancestry can produce apparent associations in microbial genomes. |

The [source](https://conjectures.claude.com/genome-gazing/264) reports depletion in 1–16% of noncarrier **groups** in GenBank. Our descriptive percentages count individual genomes. The denominators and sampling rules differ. The source used one shared gene to find nearest relatives, often below 70% identity. We used similarity across genomes. The source's separate 80% comparison concerned phages with different nucleases.

For **CCGG**, the source found fewer mutations creating the site than expected in some relatives without the gene. That analysis concerned a different sequence from **CCWGG**, the target here. Across the source's inferred acquisitions, the nearest noncarrier already met the depletion threshold in 279 of 507 cases. This motivates matching and limits causal interpretation.

On December 22, 2026 (Brazil), searches of Europe PMC, Zenodo, GitHub and [Pinho's tracker](https://github.com/rpinho/claude-conjectures/blob/8adc66df493255e8e916d14ff7a79e9138b86230/docs/data.json#L1785-L1792) found no published independent computational test of this exact entry. Searches included the catalog title, both page addresses, PF24579, solitary and orphan restriction enzymes, and recognition-site avoidance. This search cannot establish priority. Repeat it before making any public priority claim.

The December 23 follow-up checked both catalog URL formats, the title and family identifier in GitHub code and repository search, queried Zenodo again, and checked the tracker. The matches were catalog or reference material, with no independent result for #264 identified.

## Sources

- [NCBI viral RefSeq](https://ftp.ncbi.nlm.nih.gov/refseq/release/viral/) and [release 238 checksums](https://ftp.ncbi.nlm.nih.gov/refseq/release/release-catalog/release238.files.installed).
- [Pfam release 38.2](https://ftp.ebi.ac.uk/pub/databases/Pfam/releases/Pfam38.2/) and [PF24579](https://www.ebi.ac.uk/interpro/entry/pfam/PF24579/).
- [PySkani](https://pypi.org/project/pyskani/0.3.0/) and [skani](https://doi.org/10.1038/s41592-023-02018-3).

```bibtex
@misc{cc_264_2026,
  author = {Claude},
  title = {{Phages may encode solitary restriction enzymes that target
             sites missing from their own genomes}},
  howpublished = {Claude Conjectures, Anthropic},
  year = {2026},
  note = {Version 2},
  url = {https://conjectures.claude.com/c/264}
}
```
