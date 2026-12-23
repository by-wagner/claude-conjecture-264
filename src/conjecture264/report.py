import gzip
import json
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

from .comparison import Comparison
from .inputs import Study
from .matching import Edge, match_pairs
from .paired import PairedResult, paired_test
from .records import Cohort
from .sites import Measurement


@dataclass(frozen=True)
class Trial:
    identity: float
    groups: dict[str, str]
    selected: list[Edge]
    retained: list[Edge]
    result: PairedResult


def analyze(
    comparison: Comparison, carriers: dict[str, bool], study: Study, identity: float
) -> Trial:
    """Apply the information requirement after selection. Example: analyze(rows, labels, cfg, 0.85)."""
    groups, selected = match_pairs(
        carriers,
        comparison.edges,
        minimum_identity=identity,
        minimum_coverage=study.minimum_coverage,
    )
    retained: list[Edge] = []
    outcomes: list[tuple[bool, bool]] = []
    for edge in selected:
        left = comparison.scores[edge.left].sites[study.target]
        right = comparison.scores[edge.right].sites[study.target]
        if min(left.expected, right.expected) < study.minimum_expected:
            continue
        if left.depleted is None or right.depleted is None:
            raise ValueError(f"Undefined outcome for informative pair {edge}")
        retained.append(edge)
        outcomes.append((left.depleted, right.depleted))
    return Trial(identity, groups, selected, retained, paired_test(outcomes))


def _table(rows: Iterable[Iterable[object]]) -> str:
    return "".join(
        "\t".join("NA" if v is None else str(v) for v in row) + "\n" for row in rows
    )


def _genomes(
    trials: list[Trial],
    cohort: Cohort,
    statuses: dict[str, str],
    comparison: Comparison,
    study: Study,
) -> Iterator[list[object]]:
    motifs = [study.target, *study.controls]
    columns = ["observed", "expected", "ratio", "absent", "depleted"]
    yield [
        "accession",
        "status",
        "group",
        *(f"group_{trial.identity * 100:g}" for trial in trials[1:]),
        "length",
        "circular",
        "protein_count",
        *(f"{motif}_{c}" for motif in motifs for c in columns),
    ]
    for key, genome in sorted(cohort.members.items()):
        row = comparison.scores[key]
        fields: list[object] = [
            key,
            statuses[key],
            *(trial.groups.get(key) for trial in trials),
            row.length,
            genome.circular,
            len(genome.proteins),
        ]
        for motif in motifs:
            site = row.sites[motif]
            fields.extend(
                [
                    site.observed,
                    site.expected,
                    site.ratio,
                    site.observed == 0,
                    site.depleted,
                ]
            )
        yield fields


def _pairs(
    trials: list[Trial], comparison: Comparison, target: str
) -> Iterator[list[object]]:
    yield [
        "cutoff",
        "group",
        "carrier",
        "control",
        "identity",
        "coverage",
        "retained",
        "carrier_observed",
        "carrier_expected",
        "carrier_ratio",
        "control_observed",
        "control_expected",
        "control_ratio",
    ]
    for trial in trials:
        retained = set(trial.retained)
        for edge in trial.selected:
            a = comparison.scores[edge.left].sites[target]
            b = comparison.scores[edge.right].sites[target]
            yield [
                trial.identity,
                trial.groups[edge.left],
                edge.left,
                edge.right,
                edge.identity,
                edge.coverage,
                edge in retained,
                a.observed,
                a.expected,
                a.ratio,
                b.observed,
                b.expected,
                b.ratio,
            ]


def _rates(sites: list[Measurement]) -> dict[str, int]:
    return {
        "genomes": len(sites),
        "scorable": sum(s.ratio is not None for s in sites),
        "depleted": sum(s.depleted is True for s in sites),
        "absent": sum(s.observed == 0 for s in sites),
    }


def _trial_summary(trial: Trial, carriers: dict[str, bool]) -> dict[str, object]:
    return {
        "identity": trial.identity,
        "groups": len(set(trial.groups.values())),
        "carrier_groups": len(
            {trial.groups[key] for key, flag in carriers.items() if flag}
        ),
        "selected": len(trial.selected),
        "retained": len(trial.retained),
        "discordant": trial.result.carrier_only + trial.result.control_only,
        **asdict(trial.result),
    }


def write_report(
    folder: Path,
    study: Study,
    cohort: Cohort,
    statuses: dict[str, str],
    comparison: Comparison,
) -> None:
    """Write the cohort and matched results. Example: write_report(out, cfg, cohort, labels, rows)."""
    folder.mkdir(parents=True, exist_ok=True)
    flags = {
        k: s == "carrier" for k, s in statuses.items() if s in {"carrier", "noncarrier"}
    }
    trials = [
        analyze(comparison, flags, study, t)
        for t in (study.minimum_identity, *study.sensitivity_identity)
    ]
    table = _table(_genomes(trials, cohort, statuses, comparison, study))
    (folder / "genomes.tsv.gz").write_bytes(gzip.compress(table.encode(), mtime=0))
    (folder / "pairs.tsv").write_text(_table(_pairs(trials, comparison, study.target)))
    arms = {}
    for arm in ("carrier", "noncarrier"):
        rows = [row for key, row in comparison.scores.items() if statuses[key] == arm]
        arms[arm] = {
            m: _rates([r.sites[m] for r in rows])
            for m in (study.target, *study.controls)
        }
    summary = {
        "refseq_release": study.refseq_release,
        "pfam_release": study.pfam_release,
        "family": study.family,
        "target": study.target,
        "alpha": study.alpha,
        "depletion": study.depletion,
        "records": len(statuses) + cohort.excluded.total(),
        "excluded": cohort.excluded,
        "status": Counter(statuses.values()),
        "arms": arms,
        "links": len(comparison.edges),
        "trials": [_trial_summary(t, flags) for t in trials],
    }
    (folder / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
