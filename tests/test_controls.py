import unittest
from math import inf, nan

from hypothesis import given
from hypothesis import strategies as st

from conjecture264.statistics import is_depleted


class ControlTests(unittest.TestCase):
    def should_distinguishCarrierFromControl_when_onlyCarrierMeetsCutoff(self) -> None:
        carrier, control = 10, 11
        expected, cutoff = 100.0, 0.1

        calls = [
            is_depleted(observed=count, expected=expected, cutoff=cutoff)
            for count in (carrier, control)
        ]

        self.assertEqual(calls, [True, False])

    def should_allowDepletion_when_noncarrierHasFewSites(self) -> None:
        for observed in (0, 1):
            with self.subTest(observed=observed):
                self.assertTrue(
                    is_depleted(observed=observed, expected=12.5, cutoff=0.1)
                )

    def should_rejectInvalidInputs_when_ratioIsUndefined(self) -> None:
        for observed, expected, cutoff in [
            (-1, 10.0, 0.1),
            (1, 0.0, 0.1),
            (0, -5.0, 0.1),
            (0, inf, 0.1),
            (0, nan, 0.1),
            (1, 10.0, -0.01),
            (1, 10.0, 1.1),
            (1, 10.0, nan),
        ]:
            with (
                self.subTest(observed=observed, expected=expected, cutoff=cutoff),
                self.assertRaises(ValueError),
            ):
                is_depleted(observed=observed, expected=expected, cutoff=cutoff)

    @given(st.integers(0, 200), st.integers(1, 100))
    def should_keepClassification_when_bothCountsScale(
        self, count: int, scale: int
    ) -> None:
        result = is_depleted(
            observed=count * scale, expected=200.0 * scale, cutoff=0.25
        )

        self.assertEqual(result, count <= 50)
