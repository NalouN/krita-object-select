"""Tries both methods on an image file, to look into a bad result without opening Krita.

    python tools/segment_image.py photo.png --box 120 80 640 700
    python tools/segment_image.py photo.png --out preview.png

--box is the rough selection: left, top, right, bottom in pixels. By default, the image without its outer 10 %.
"""
import argparse
import os
import sys

import _common as c


def main():
    c.utf8_console()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("image")
    parser.add_argument("--box", type=int, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--out", default="segment_preview.png")
    args = parser.parse_args()
    return c.run_in_krita("segment", image=os.path.abspath(args.image), box=args.box, out=os.path.abspath(args.out))


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
