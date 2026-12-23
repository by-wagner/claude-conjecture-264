import unittest

from hypothesis import given
from hypothesis import strategies as st

from conjecture264.matching import Edge, match_pairs


class MatchingTests(unittest.TestCase):
    def should_keepOneDirectPair_when_sameStatusBridgeJoinsTwoGroups(self) -> None:
        carriers = {"a": False, "b": True, "c": True, "d": False, "e": True}
        edges = [
            Edge("a", "b", 0.9, 0.99),
            Edge("d", "c", 0.95, 0.8),
            Edge("b", "c", 0.99, 1.0),
        ]

        groups, pairs = match_pairs(
            carriers, iter(edges), minimum_identity=0.85, minimum_coverage=0.70
        )

        self.assertEqual(groups, {"a": "a", "b": "a", "c": "a", "d": "a", "e": "e"})
        self.assertEqual(pairs, [Edge("c", "d", 0.95, 0.8)])

    def should_keepBothGroups_when_linksAreOnBoundaryButBridgeFallsShort(self) -> None:
        carriers = {"a": True, "b": False, "c": True, "d": False}
        exact = [Edge("a", "b", 0.85, 0.70), Edge("c", "d", 0.9, 0.75)]
        weak = [Edge("b", "c", 0.849, 1.0), Edge("a", "d", 1.0, 0.699)]

        groups, pairs = match_pairs(
            carriers, exact + weak, minimum_identity=0.85, minimum_coverage=0.70
        )

        self.assertEqual(groups, {"a": "a", "b": "a", "c": "c", "d": "c"})
        self.assertEqual(pairs, exact)

    @given(st.permutations([0, 1, 2, 3]), st.booleans())
    def should_breakTiesByCoverageThenIds_when_linksAreReordered(
        self, order: list[int], reverse: bool
    ) -> None:
        carriers = {"a": True, "b": True, "w": False, "x": False, "y": False}
        edges = [
            Edge("a", "w", 0.9, 0.75),
            Edge("b", "w", 0.9, 0.8),
            Edge("a", "y", 0.9, 0.8),
            Edge("a", "x", 0.9, 0.8),
        ]
        if reverse:
            edges = [Edge(e.right, e.left, e.identity, e.coverage) for e in edges]

        _, pairs = match_pairs(
            carriers,
            (edges[i] for i in order),
            minimum_identity=0.85,
            minimum_coverage=0.7,
        )

        self.assertEqual(pairs, [Edge("a", "x", 0.9, 0.8)])
