import unittest
from itertools import product

from hypothesis import given
from hypothesis import strategies as st

from conjecture264.paired import PairedResult, paired_test


class PairedTests(unittest.TestCase):
    def should_countTiesInDifference_when_sixPairsFavorCarrier(self) -> None:
        pairs = [(True, False)] * 6 + [(True, True), (False, False)]

        result = paired_test(iter(pairs))

        self.assertEqual(result, PairedResult(1, 6, 0, 1, 0.75, 0.03125))

    def should_reportNoEstimate_when_noPairsRemain(self) -> None:
        result = paired_test([])

        self.assertEqual(result, PairedResult(0, 0, 0, 0, None, None))

    def should_omitProbability_when_onlyTiesRemain(self) -> None:
        pairs = [(False, False), (True, True), (True, True)]

        result = paired_test(pairs)

        self.assertEqual(result, PairedResult(2, 0, 0, 1, 0.0, None))

    def should_capProbabilityAtOne_when_discordantCountsMatch(self) -> None:
        pairs = [(True, False), (False, True)]

        result = paired_test(pairs)

        self.assertEqual(result, PairedResult(0, 1, 1, 0, 0.0, 1.0))

    @given(st.lists(st.tuples(st.booleans(), st.booleans()), max_size=8))
    def should_matchAllLabelSwaps_when_sampleIsSmall(
        self, pairs: list[tuple[bool, bool]]
    ) -> None:
        differences = [left - right for left, right in pairs]
        observed = abs(sum(differences))
        swaps = product(*[(d, -d) for d in differences])
        extreme = sum(abs(sum(swap)) >= observed for swap in swaps)

        result = paired_test(pairs)

        expected = extreme / (2 ** len(pairs)) if any(differences) else None
        self.assertEqual(result.p_value, expected)
        if pairs:
            self.assertEqual(result.difference, sum(differences) / len(pairs))
