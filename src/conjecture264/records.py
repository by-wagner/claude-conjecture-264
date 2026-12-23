import gzip
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TextIO

from Bio import SeqIO
from Bio.SeqRecord import SeqRecord


@dataclass(frozen=True)
class Genome:
    accession: str
    circular: bool
    proteins: list[str]


@dataclass(frozen=True)
class Cohort:
    members: dict[str, Genome]
    excluded: Counter[str]


def extract_record(record: SeqRecord) -> Genome | str:
    """Return the mapped record or its first exclusion. Example: extract_record(record)."""
    if not record.id:
        raise ValueError(f"Expected a versioned record identifier, got {record.id!r}")
    tags = record.annotations
    if "Caudoviricetes" not in str(tags.get("taxonomy", "")):
        return "outside_class"
    if "phage" not in str(tags.get("organism", "")).lower():
        return "organism_name"
    if "DNA" not in str(tags.get("molecule_type", "")):
        return "non_dna"
    if "complete genome" not in record.description.lower():
        return "not_complete"
    if not len(record) or set(str(record.seq).upper()) - set("ACGT"):
        return "ambiguous"
    ids = [
        p
        for f in record.features
        if f.type == "CDS"
        for p in f.qualifiers.get("protein_id", [])
    ]
    if not ids:
        return "no_proteins"
    return Genome(record.id, tags.get("topology") == "circular", ids)


def parse_records(handle: TextIO, format_name: str) -> Iterator[SeqRecord]:
    """Give the external parser a typed boundary. Example: parse_records(stream, "genbank")."""
    reader: Callable[[TextIO, str], Iterator[SeqRecord]] = SeqIO.parse
    return reader(handle, format_name)


def annotations(archive: Path) -> Iterator[Genome | str]:
    """Stream a compressed GenBank archive. Example: annotations(path)."""
    with gzip.open(archive, "rt") as handle:
        for index, record in enumerate(parse_records(handle, "genbank"), 1):
            if index % 2000 == 0:
                print(f"Read {index:,} genome annotations", flush=True)
            yield extract_record(record)


def read_cohort(records: Iterable[Genome | str], folder: Path) -> Cohort:
    """Reuse only a completed annotation pass. Example: read_cohort(records, folder)."""
    path = folder / "records.jsonl"
    if not path.exists():
        partial = path.with_suffix(".partial")
        with partial.open("w") as output:
            for item in records:
                output.write(
                    json.dumps(item if isinstance(item, str) else asdict(item)) + "\n"
                )
        partial.replace(path)
    members: dict[str, Genome] = {}
    excluded: Counter[str] = Counter()
    with path.open() as rows:
        for item in map(json.loads, rows):
            if isinstance(item, str):
                excluded[item] += 1
            else:
                genome = Genome(**item)
                members[genome.accession] = genome
    return Cohort(members, excluded)
