import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.inputs import Archive, classify, load_config


class InputTests(unittest.TestCase):
    def should_rejectWrongContent_when_lengthIsCorrect(self) -> None:
        source = Archive("https://example.com/a", "900150983cd24fb0d6963f7d28e17f72", 3)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "a"
            path.write_bytes(b"abc")
            source.verify(path)
            path.write_bytes(b"abd")

            with self.assertRaisesRegex(ValueError, "checksum"):
                source.verify(path)

    def should_excludeUncertainCalls_when_proteinsAreMissingOrPartnerDetected(
        self,
    ) -> None:
        ids = ["p1", "p2"]
        for markers, partners, missing, status in [
            (set(), set(), set(), "noncarrier"),
            ({"p2"}, set(), set(), "carrier"),
            ({"p1"}, {"p2"}, set(), "possible_partner"),
            (set(), {"p2"}, set(), "possible_partner"),
            (set(), set(), {"p1"}, "incomplete"),
        ]:
            with self.subTest(status=status):
                result = classify(ids, markers, partners, missing)

                self.assertEqual(result, status)

    def should_readProtocol_when_manifestsAreComplete(self) -> None:
        study, files = load_config(Path("config/study.toml"))

        self.assertEqual(study.target, "CCWGG")
        self.assertEqual(len(files), 4)
        self.assertEqual(study.depletion, 0.10)
