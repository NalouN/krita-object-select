"""Runs the tests inside Krita, without opening its window: python tools/run_tests.py

    python tools/run_tests.py                          # everything
    python tools/run_tests.py test_segmentation.py     # one file
"""
import sys

import _common as c

if __name__ == "__main__":
    c.utf8_console()
    sys.exit(0 if c.run_in_krita("tests", pattern=sys.argv[1] if len(sys.argv) > 1 else "test_*.py") else 1)
