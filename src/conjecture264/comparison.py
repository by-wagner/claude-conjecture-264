import gzip
import json
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

import pyskani

from .inputs import Study
from .matching import Edge
from .records import Genome, parse_records
from .sites import Measurement, measure


@dataclass(frozen=True)
class Scores:
    length: int
    sites: dict[str, Measurement]


@dataclass(frozen=True)
class Comparison:
    scores: dict[str, Scores]
    edges: list[Edge]

    def save(self, path: Path) -> None:
        """Replace a checkpoint atomically. Example: comparison.save(path)."""
        temporary = path.with_suffix(".partial")
        temporary.write_text(json.dumps(asdict(self)))
        temporary.replace(path)

    @classmethod
    def load(cls, path: Path) -> "Comparison":
        """Read typed summary rows. Example: Comparison.load(path)."""
        saved = json.loads(path.read_text())
        scores = {
            key: Scores(
                row["length"],
                {name: Measurement(**site) for name, site in row["sites"].items()},
            )
            for key, row in saved["scores"].items()
        }
        return cls(scores, [Edge(**e) for e in saved["edges"]])


def genomes(archive: Path) -> Iterator[tuple[str, str]]:
    """Stream existing genomic records. Example: genomes(fasta_path)."""
    with gzip.open(archive, "rt") as stream:
        for record in parse_records(stream, "fasta"):
            if not record.id:
                raise ValueError(f"Expected a FASTA identifier, got {record.id!r}")
            yield record.id, str(record.seq).upper()


def _links(
    db: pyskani.Database, name: str, sequence: str, study: Study
) -> Iterator[Edge]:
    # Each genome is compared against earlier sketches exactly once in file order.
    hits = db.query(name, sequence, cutoff=study.screen, learned_ani=False)
    # Equal-scoring hits may arrive in different orders on repeated queries.
    for hit in sorted(hits, key=lambda item: item.reference_name):
        coverage = min(hit.query_fraction, hit.reference_fraction)
        if (
            hit.identity >= study.minimum_identity
            and coverage >= study.minimum_coverage
        ):
            yield Edge(name, hit.reference_name, hit.identity, coverage)
    db.sketch(name, sequence)


def compare(
    sequences: Iterable[tuple[str, str]],
    members: dict[str, Genome],
    statuses: dict[str, str],
    study: Study,
    checkpoint: Path | None = None,
) -> Comparison:
    """Make measurements and independent links. Example: compare(rows, records, labels, study)."""
    result = (
        Comparison.load(checkpoint)
        if checkpoint and checkpoint.exists()
        else Comparison({}, [])
    )
    scores, edges = result.scores, result.edges
    done = iter(tuple(scores))
    seen: set[str] = set()
    db = pyskani.Database(
        compression=study.compression, marker_compression=study.marker_compression
    )
    for key, sequence in sequences:
        if key not in members:
            continue
        if key in seen:
            raise ValueError(f"Duplicate genome {key}, expected unique identifiers")
        seen.add(key)
        eligible = statuses[key] in {"carrier", "noncarrier"}
        if prior := next(done, None):
            if prior != key:
                raise ValueError(f"Expected checkpoint identifier {prior}, got {key}")
            if eligible:
                db.sketch(key, sequence)
            continue
        sites = {
            motif: measure(
                sequence, motif, circular=members[key].circular, cutoff=study.depletion
            )
            for motif in (study.target, *study.controls)
        }
        scores[key] = Scores(len(sequence), sites)
        if eligible:
            edges.extend(_links(db, key, sequence, study))
        if len(scores) % 500 == 0:
            if checkpoint:
                result.save(checkpoint)
            print(f"Compared {len(scores):,} / {len(members):,} genomes", flush=True)
    if missing := members.keys() - seen:
        raise ValueError(
            f"Missing FASTA records for {len(missing)} genomes including {min(missing)}"
        )
    if checkpoint:
        result.save(checkpoint)
    return result
