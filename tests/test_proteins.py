import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.proteins import Block, cached_block, check_profiles


class ProteinTests(unittest.TestCase):
    def should_stopBeforeClassification_when_profileIsMissing(self) -> None:
        with self.assertRaisesRegex(ValueError, "second"):
            check_profiles({"first", "second"}, {"first"})

    def should_reuseOnlyCompletedBlocks_when_scanIsResumed(self) -> None:
        result = Block(["a"], ["b"])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "1.json"
            path.with_suffix(".partial").write_text("{")

            first = cached_block(path, lambda: result)
            resumed = cached_block(path, lambda: Block([], []))

            self.assertEqual(first, result)
            self.assertEqual(resumed, result)
