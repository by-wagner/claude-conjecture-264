from math import isfinite


def is_depleted(*, observed: int, expected: float, cutoff: float) -> bool:
    """Check depletion. Example: is_depleted(observed=10, expected=100, cutoff=0.1)."""
    if observed < 0:
        raise ValueError(f"Observed count must be nonnegative, got {observed}")
    if not isfinite(expected) or expected <= 0:
        raise ValueError(f"Expected count must be positive and finite, got {expected}")
    if not 0 <= cutoff <= 1:
        raise ValueError(f"Cutoff must lie in [0, 1], got {cutoff}")
    return observed / expected <= cutoff
