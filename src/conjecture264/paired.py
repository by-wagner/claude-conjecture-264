from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from math import comb


@dataclass(frozen=True)
class PairedResult:
    both: int
    carrier_only: int
    control_only: int
    neither: int
    difference: float | None
    p_value: float | None


def paired_test(outcomes: Iterable[tuple[bool, bool]]) -> PairedResult:
    """Test paired depletion by swapping labels. Example: paired_test([(True, False)])."""
    counts = Counter(outcomes)
    carrier_only = counts[True, False]
    control_only = counts[False, True]
    total = counts.total()
    difference = (carrier_only - control_only) / total if total else None

    # Ties count toward the effect but cannot change direction under a swap.
    discordant = carrier_only + control_only
    p_value = None
    if discordant:
        smaller = min(carrier_only, control_only)
        tail = sum(comb(discordant, i) for i in range(smaller + 1))
        p_value = min(1.0, 2 * tail / (2**discordant))

    return PairedResult(
        counts[True, True],
        carrier_only,
        control_only,
        counts[False, False],
        difference,
        p_value,
    )
