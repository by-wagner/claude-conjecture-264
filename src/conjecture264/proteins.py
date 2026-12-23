from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from functools import partial
from pathlib import Path

from pyhmmer import easel, hmmer, plan7

from .inputs import Study, classify
from .records import Cohort


@dataclass(frozen=True)
class Block:
    markers: list[str]
    partners: list[str]


def check_profiles(required: set[str], found: set[str]) -> None:
    """Require all reference families. Example: check_profiles(wanted, available)."""
    if missing := required - found:
        raise ValueError(f"Missing required Pfam profiles {sorted(missing)}")


def cached_block(path: Path, search: Callable[[], Block]) -> Block:
    """Reuse complete scans. Example: cached_block(path, search)."""
    if path.exists():
        return Block(**json.loads(path.read_text()))
    result = search()
    temporary = path.with_suffix(".partial")
    temporary.write_text(json.dumps(asdict(result)))
    temporary.replace(path)
    return result


def _profiles(path: Path, study: Study) -> list[plan7.HMM[easel.AA]]:
    required = {study.family, *study.methylases}
    selected: dict[str, plan7.HMM[easel.AA]] = {}
    with plan7.HMMFile(path, alphabet=easel.Alphabet.amino()) as profiles:
        for model in profiles:
            accession = (model.accession or "").split(".")[0]
            if accession in required:
                selected[accession] = model
    check_profiles(required, set(selected))
    return list(selected.values())


def _search(
    models: list[plan7.HMM[easel.AA]],
    proteins: Iterable[easel.DigitalSequence[easel.Alphabet]],
    study: Study,
) -> Block:
    result = Block([], [])
    for hits in hmmer.hmmsearch(
        models, proteins, cpus=study.threads, bit_cutoffs="gathering"
    ):
        family = (hits.query.accession or "").split(".")[0]
        destination = result.markers if family == study.family else result.partners
        destination.extend(
            hit.name for hit in hits.included if any(hit.domains.included)
        )
    return result


def scan(
    archive: Path,
    profiles: Path,
    study: Study,
    folder: Path,
    cohort: Cohort,
) -> dict[str, str]:
    """Classify mapped genomes in bounded blocks. Example: scan(faa, hmm, cfg, cache, cohort)."""
    models = _profiles(profiles, study)
    missing = {p for genome in cohort.members.values() for p in genome.proteins}
    markers: set[str] = set()
    partners: set[str] = set()
    alphabet: easel.Alphabet = easel.Alphabet.amino()
    with easel.SequenceFile(archive, digital=True, alphabet=alphabet) as records:
        index = 0
        while block := records.read_block(sequences=study.protein_block):
            index += 1
            missing.difference_update(seq.name for seq in block)
            hits = cached_block(
                folder / f"hits-{index}.json", partial(_search, models, block, study)
            )
            markers.update(hits.markers)
            partners.update(hits.partners)
            if index % 10 == 0:
                print(f"Checked {index * study.protein_block:,} proteins", flush=True)
    return {
        key: classify(g.proteins, markers, partners, missing)
        for key, g in cohort.members.items()
    }
