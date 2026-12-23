from dataclasses import dataclass
from itertools import pairwise

from .statistics import is_depleted


@dataclass(frozen=True)
class Measurement:
    observed: int
    expected: float
    ratio: float | None
    depleted: bool | None


def _occurrences(sequence: str, word: str) -> int:
    count = 0
    position = sequence.find(word)
    while position != -1:
        count += 1
        position = sequence.find(word, position + 1)
    return count


def _probability(sequence: str, word: str, circular: bool) -> float:
    transitions = sequence + sequence[:1] if circular else sequence
    probability = sequence.count(word[0]) / len(sequence)
    for a, b in pairwise(word):
        starts = transitions.count(a, 0, -1)
        if not starts:
            return 0.0
        # For repeated letters, str.count("CC") would miss overlaps in "CCC".
        hits = (
            transitions.count(a + b)
            if a != b
            else starts - sum(transitions.count(a + x) for x in "ACGT" if x != a)
        )
        probability *= hits / starts
    return probability


def measure(sequence: str, motif: str, *, circular: bool, cutoff: float) -> Measurement:
    """Score one word. Example: measure("AACC", "CAA", circular=True, cutoff=0.1)."""
    if not motif or len(sequence) < len(motif) or motif.count("W") > 1:
        raise ValueError(f"Invalid motif {motif!r} for sequence length {len(sequence)}")
    words = [motif.replace("W", x) for x in "AT"] if "W" in motif else [motif]
    starts = len(sequence) if circular else len(sequence) - len(motif) + 1
    text = sequence + sequence[: len(motif) - 1] if circular else sequence
    count = sum(_occurrences(text, word) for word in words)
    expected = starts * sum(_probability(sequence, word, circular) for word in words)
    if expected == 0:
        return Measurement(count, expected, None, None)
    depleted = is_depleted(observed=count, expected=expected, cutoff=cutoff)
    return Measurement(count, expected, count / expected, depleted)
