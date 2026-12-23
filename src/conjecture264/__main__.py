from collections import Counter
from hashlib import sha256
from pathlib import Path

from .comparison import compare, genomes
from .inputs import load_config
from .proteins import scan
from .records import annotations, read_cohort
from .report import write_report


def cache_folder(root: Path) -> Path:
    """Namespace checkpoints by fixed inputs and analysis code. Example: cache_folder(Path.cwd())."""
    digest = sha256()
    for path in [root / "config/study.toml", root / "uv.lock"]:
        digest.update(path.read_bytes())
    for module in (
        "records",
        "proteins",
        "inputs",
        "sites",
        "statistics",
        "comparison",
    ):
        digest.update((root / "src/conjecture264" / f"{module}.py").read_bytes())
    return root / "data/cache" / digest.hexdigest()[:16]


def main(root: Path) -> None:
    """Run the study from the repository root. Example: main(Path.cwd())."""
    study, files = load_config(root / "config/study.toml")
    cache = cache_folder(root)
    cache.mkdir(parents=True, exist_ok=True)
    print(f"Checking {len(files)} source archives. Checkpoints in {cache}", flush=True)
    fna, faa, gb, hmm = (file.fetch(root / "data/raw") for file in files)
    cohort = read_cohort(annotations(gb), cache)
    print(f"Retained {len(cohort.members):,} annotated genomes", flush=True)
    labels = scan(faa, hmm, study, cache, cohort)
    print(f"Screen counts {Counter(labels.values())}", flush=True)
    rows = compare(
        genomes(fna), cohort.members, labels, study, cache / "comparison.json"
    )
    write_report(root / "results", study, cohort, labels, rows)
    print(f"Wrote {len(rows.scores):,} genome rows. See results/summary.json")


if __name__ == "__main__":
    main(Path.cwd())
