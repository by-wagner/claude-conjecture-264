import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.comparison import compare
from conjecture264.inputs import load_config
from conjecture264.records import Genome


class ComparisonTests(unittest.TestCase):
    def should_restoreLinks_when_restartingFromSavedComparison(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        seq = "".join(random.Random(2).choices("ACGT", k=40000))
        status = {"a": "carrier", "b": "noncarrier", "c": "noncarrier"}
        members = {key: Genome(key, False, [key]) for key in status}
        with TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "comparison.json"
            compare(
                [("a", seq), ("b", seq)],
                {k: members[k] for k in "ab"},
                status,
                study,
                checkpoint,
            )
            self.assertTrue(checkpoint.exists())

            resumed = compare(
                [(k, seq) for k in "abc"], members, status, study, checkpoint
            )
            clean = compare([(k, seq) for k in "abc"], members, status, study)

            self.assertEqual(resumed, clean)
            self.assertEqual(len(resumed.edges), 3)

    def should_pairEligibleCopies_when_thirdCopyHasPossiblePartner(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        sequence = "".join(random.Random(1).choices("ACGT", k=40000))
        status = {"a": "carrier", "b": "noncarrier", "c": "possible_partner"}
        members = {key: Genome(key, False, [key]) for key in status}

        result = compare(((key, sequence) for key in status), members, status, study)

        self.assertEqual(set(result.scores), set(status))
        self.assertEqual(
            set(result.scores["a"].sites), {"CCWGG", "CATG", "CCGG", "GATC"}
        )
        self.assertEqual(len(result.edges), 1)
        link = result.edges[0]
        self.assertEqual({link.left, link.right}, {"a", "b"})
        self.assertAlmostEqual(link.identity, 1.0)
        self.assertGreater(link.coverage, 0.98)

    def should_failClosed_when_genomeIsMissing(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        members = {"absent": Genome("absent", True, ["p.1"])}

        with self.assertRaisesRegex(ValueError, "absent"):
            compare(iter([]), members, {"absent": "noncarrier"}, study)
