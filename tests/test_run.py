import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from conjecture264.__main__ import cache_folder


class RunTests(unittest.TestCase):
    def should_separateCheckpoints_when_inputsOrAnalysisChange(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            src = root / "src/conjecture264"
            src.mkdir(parents=True)
            inputs = [
                root / "config/study.toml",
                root / "uv.lock",
                *(
                    src / f"{name}.py"
                    for name in (
                        "records",
                        "proteins",
                        "inputs",
                        "sites",
                        "statistics",
                        "comparison",
                    )
                ),
            ]
            for path in inputs:
                path.write_text("base")

            original = cache_folder(root)
            locations = {original}
            for path in inputs:
                path.write_text("changed")
                locations.add(cache_folder(root))

            self.assertEqual(len(locations), len(inputs) + 1)
            for path in inputs:
                path.write_text("base")
            self.assertEqual(cache_folder(root), original)
