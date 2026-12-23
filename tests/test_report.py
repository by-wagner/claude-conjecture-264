import gzip
import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.comparison import Comparison, Scores
from conjecture264.inputs import load_config
from conjecture264.matching import Edge
from conjecture264.records import Cohort, Genome
from conjecture264.report import analyze, write_report
from conjecture264.sites import Measurement


class ReportTests(unittest.TestCase):
    def should_reportTiesAndMissingValues_when_noDirectionalEvidence(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        status = {"a": "carrier", "b": "noncarrier", "c": "possible_partner"}
        members = {key: Genome(key, False, [key]) for key in status}
        sites = {motif: Measurement(0, 0.0, None, None) for motif in study.controls}
        sites[study.target] = Measurement(0, 12, 0.0, True)
        rows = Comparison(
            {k: Scores(100, sites) for k in status}, [Edge("a", "b", 0.90, 0.72)]
        )
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_report(folder, study, Cohort(members, Counter()), status, rows)

            self.assertTrue((folder / "summary.json").exists())
            summary = json.loads((folder / "summary.json").read_text())
            self.assertEqual(summary["trials"][0]["both"], 1)
            self.assertIsNone(summary["trials"][0]["p_value"])
            self.assertEqual(summary["trials"][2]["selected"], 0)
            self.assertEqual(summary["arms"]["carrier"]["CCWGG"]["absent"], 1)
            self.assertEqual(summary["arms"]["noncarrier"]["GATC"]["scorable"], 0)
            self.assertEqual(len((folder / "pairs.tsv").read_text().splitlines()), 3)
            with gzip.open(folder / "genomes.tsv.gz", "rt") as stream:
                lines = stream.readlines()
            self.assertEqual(len(lines), 4)
            self.assertIn("possible_partner", lines[-1])
            self.assertIn("NA", lines[-1])
            header = lines[0].split()
            self.assertIn("group_90", header)
            self.assertIn("group_95", header)
            self.assertEqual(lines[2].split()[header.index("group_90")], "a")
            self.assertEqual(lines[2].split()[header.index("group_95")], "b")

    def should_keepUninformativeMatch_when_runnerUpWouldQualify(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        flags = {"a": True, "b": False, "c": False}
        scores = {
            "a": Scores(100, {"CCWGG": Measurement(0, 20, 0.0, True)}),
            "b": Scores(100, {"CCWGG": Measurement(5, 5, 1.0, False)}),
            "c": Scores(100, {"CCWGG": Measurement(20, 20, 1.0, False)}),
        }
        edges = [Edge("a", "b", 0.96, 1.0), Edge("a", "c", 0.90, 1.0)]

        trial = analyze(Comparison(scores, edges), flags, study, 0.85)

        self.assertEqual(trial.selected, [edges[0]])
        self.assertEqual(trial.retained, [])
        self.assertIsNone(trial.result.difference)
        self.assertIsNone(trial.result.p_value)

    def should_keepThresholdPair_when_bothExpectationsAreExactlyTen(self) -> None:
        study, _ = load_config(Path("config/study.toml"))
        flags = {"a": True, "b": False}
        scores = {
            "a": Scores(100, {"CCWGG": Measurement(1, 10, 0.1, True)}),
            "b": Scores(100, {"CCWGG": Measurement(2, 10, 0.2, False)}),
        }
        edges = [Edge("a", "b", 0.96, 1.0)]

        trial = analyze(Comparison(scores, edges), flags, study, 0.85)

        self.assertEqual(trial.result.difference, 1.0)
        self.assertEqual(trial.result.p_value, 1.0)
