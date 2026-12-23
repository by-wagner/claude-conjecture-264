import unittest
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.records import Genome, extract_record, parse_records, read_cohort


class RecordTests(unittest.TestCase):
    def should_retainVersionedIds_when_annotationsAreComplete(self) -> None:
        text = """LOCUS       demo                       6 bp    DNA     circular PHG 01-JAN-2020
DEFINITION  demo, complete genome.
ACCESSION   demo
VERSION     demo.1
SOURCE      sample phage
  ORGANISM  sample phage
            Viruses; Caudoviricetes.
FEATURES             Location/Qualifiers
     CDS             1..6
                     /protein_id="p.1"
ORIGIN
        1 aacctt
//
"""
        record = next(parse_records(StringIO(text), "genbank"))

        result = extract_record(record)

        self.assertEqual(result, Genome("demo.1", True, ["p.1"]))
        ambiguous = next(
            parse_records(StringIO(text.replace("aacctt", "aacntt")), "genbank")
        )
        other = next(
            parse_records(StringIO(text.replace("Caudoviricetes", "Other")), "genbank")
        )
        self.assertEqual(extract_record(ambiguous), "ambiguous")
        self.assertEqual(extract_record(other), "outside_class")

    def should_ignorePartialCache_when_resumeFollowsInterruption(self) -> None:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "records.partial").write_text('{"id":')
            expected = Genome("demo.1", False, ["p.1"])
            calls: list[Genome | str] = [expected, "ambiguous"]

            cohort = read_cohort(iter(calls), folder)
            resumed = read_cohort(iter([]), folder)

            self.assertEqual(cohort, resumed)
            self.assertEqual(resumed.members, {"demo.1": expected})
            self.assertEqual(resumed.excluded["ambiguous"], 1)
