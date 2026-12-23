import unittest

from hypothesis import given
from hypothesis import strategies as st

from conjecture264.sites import measure


class SiteTests(unittest.TestCase):
    def should_measureExamples_when_countsAreKnown(self) -> None:
        cases = [
            ("AACC", "CAA", True, 1, 0.5),
            ("AACC", "AAC", False, 1, 0.25),
            ("AAAA", "AAA", False, 2, 2.0),
            ("CCAGGCCTGGCCCGG", "CCWGG", False, 2, 11 * 7 / 15 * 4 / 7 * 2 / 7 * 3 / 5),
        ]
        for seq, motif, circular, count, expected in cases:
            with self.subTest(seq=seq, motif=motif):
                row = measure(seq, motif, circular=circular, cutoff=0.1)

                self.assertEqual(row.observed, count)
                self.assertAlmostEqual(row.expected, expected)
                self.assertEqual(row.ratio, row.observed / row.expected)
                self.assertFalse(row.depleted)

    def should_leaveRatioUndefined_when_expectedIsZero(self) -> None:
        row = measure("AAAAA", "GATC", circular=False, cutoff=0.1)

        self.assertIsNone(row.depleted)
        self.assertIsNone(row.ratio)

    @given(st.text(alphabet="ACGT", min_size=5, max_size=80))
    def should_preserveEstimate_when_circleOriginChanges(self, sequence: str) -> None:
        rotated = sequence[1:] + sequence[0]

        left = measure(sequence, "CCWGG", circular=True, cutoff=0.1)
        right = measure(rotated, "CCWGG", circular=True, cutoff=0.1)

        self.assertEqual(left, right)
