"""Runs the tests inside Krita, without opening its window: python tools/run_tests.py

    python tools/run_tests.py                          # everything
    python tools/run_tests.py test_segmentation.py     # one file
    python tools/run_tests.py --zip dist/krita-object-select.zip   # the release, imported by Krita's own importer
    python tools/run_tests.py --zip https://...        # the same, downloaded by Krita as with "Import from Web"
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
    release = args.zip
    if release and not release.startswith("https://"):
        release = os.path.abspath(release)
    timeout = 600 if release else 120  # time to download it
    sys.exit(0 if c.run_in_krita("tests", timeout=timeout, pattern=args.pattern, zip=release) else 1)
