"""Run all should_* checks with PYTHONPATH=src python -m tests."""

import unittest


def main() -> int:
    """Run the suite and fail on empty discovery. Example: python -m tests."""
    loader = unittest.TestLoader()
    loader.testMethodPrefix = "should_"
    suite = loader.discover("tests")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return int(not result.wasSuccessful() or result.testsRun == 0)


if __name__ == "__main__":
    raise SystemExit(main())
