"""Runs the tests inside Krita, without opening its window: python tools/run_tests.py

    python tools/run_tests.py                          # everything
    python tools/run_tests.py test_segmentation.py     # one file
    python tools/run_tests.py --zip dist/krita-object-select.zip   # the release, imported by Krita's own importer
"""
import argparse
import os
import sys

import _common as c

if __name__ == "__main__":
    c.utf8_console()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pattern", nargs="?", default="test_*.py")
    parser.add_argument("--zip")
    args = parser.parse_args()
    sys.exit(0 if c.run_in_krita("tests", pattern=args.pattern, zip=args.zip and os.path.abspath(args.zip)) else 1)
