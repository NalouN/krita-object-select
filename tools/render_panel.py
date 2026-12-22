"""Draws the panel for the READMEs: docs/images/panel.png and panel.fr.png.

    python tools/render_panel.py

It is the real panel (docker.py) with Krita's own icons, drawn without a window. Run it again after changing the panel.
"""
import os
import sys

import _common as c


def main():
    c.utf8_console()
    images = os.path.join(c.ROOT, "docs", "images")
    return all([c.run_in_krita("panel", lang=lang, out=os.path.join(images, name))
                for lang, name in (("en", "panel.png"), ("fr", "panel.fr.png"))])


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
