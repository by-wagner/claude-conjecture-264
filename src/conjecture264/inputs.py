import hashlib
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Study:
    refseq_release: int
    pfam_release: str
    family: str
    methylases: list[str]
    target: str
    controls: list[str]
    depletion: float
    minimum_expected: float
    minimum_identity: float
    minimum_coverage: float
    sensitivity_identity: list[float]
    alpha: float
    compression: int
    marker_compression: int
    screen: float
    protein_block: int
    threads: int


@dataclass(frozen=True)
class Archive:
    url: str
    md5: str
    size: int

    def verify(self, path: Path) -> None:
        """Match the publisher's integrity check. Example: archive.verify(path)."""
        size = path.stat().st_size
        if size != self.size:
            raise ValueError(f"{path} has {size} bytes, expected {self.size}")
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "md5").hexdigest()
        if digest != self.md5:
            raise ValueError(f"{path} checksum {digest}, expected {self.md5}")

    def fetch(self, directory: Path) -> Path:
        """Resume partial HTTPS downloads. Example: archive.fetch(Path("data/raw"))."""
        url = urlsplit(self.url)
        if url.scheme != "https" or not Path(url.path).name:
            raise ValueError(f"Expected an HTTPS archive URL, got {self.url!r}")
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / Path(url.path).name
        if not path.exists() or path.stat().st_size < self.size:
            subprocess.run(
                [
                    "curl",
                    "--fail",
                    "--location",
                    "--proto",
                    "=https",
                    "--retry",
                    "3",
                    "--continue-at",
                    "-",
                    "--output",
                    str(path),
                    self.url,
                ],
                check=True,
            )
        self.verify(path)
        return path


def load_config(path: Path) -> tuple[Study, list[Archive]]:
    """Read the frozen protocol. Example: load_config(Path("config/study.toml"))."""
    with path.open("rb") as handle:
        config = tomllib.load(handle)
    study = Study(**config["study"])
    for fraction in (
        study.depletion,
        study.alpha,
        study.minimum_identity,
        study.minimum_coverage,
        *study.sensitivity_identity,
    ):
        if not 0 < fraction <= 1:
            raise ValueError(f"Expected a fraction in (0, 1], got {fraction}")
    if study.protein_block <= 0 or study.threads <= 0:
        raise ValueError(
            f"Expected positive block and thread counts, got {study.protein_block}, {study.threads}"
        )
    return study, [Archive(**item) for item in config["files"]]


def classify(
    ids: list[str], markers: set[str], partners: set[str], missing: set[str]
) -> str:
    """Separate uncertain annotations. Example: classify(["p"], {"p"}, set(), set())."""
    if not ids or not missing.isdisjoint(ids):
        return "incomplete"
    if not partners.isdisjoint(ids):
        return "possible_partner"
    return "noncarrier" if markers.isdisjoint(ids) else "carrier"
