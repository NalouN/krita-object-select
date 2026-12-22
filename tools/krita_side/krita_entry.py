"""Runs inside Krita, started by ``run_in_krita`` (tools/_common.py). Not meant to be run directly."""
import json
import os
import sys
import traceback
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_tests(options):
    suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), pattern=options["pattern"])
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return result.wasSuccessful() and result.testsRun > 0


def segment(options):
    """Runs both methods on an image file and writes a side-by-side preview."""
    import time

    import cv2
    import numpy as np
    from object_select import segmentation

    # imdecode and tofile: cv2.imread and imwrite do not support accents in Windows paths.
    image = cv2.imdecode(np.fromfile(options["image"], np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Not a readable image: " + options["image"])
    h, w = image.shape[:2]
    left, top, right, bottom = options["box"] or (w // 10, h // 10, w - w // 10, h - h // 10)
    left, top, right, bottom = max(0, left), max(0, top), min(w, right), min(h, bottom)
    if right - left < 4 or bottom - top < 4:
        raise ValueError("The box is empty or outside the image ({} x {}).".format(w, h))

    # Same margin as the plugin.
    from object_select.extension import MARGIN
    margin = int(max(right - left, bottom - top) * MARGIN) + 2
    x0, y0, x1, y1 = max(0, left - margin), max(0, top - margin), min(w, right + margin), min(h, bottom + margin)
    crop = np.ascontiguousarray(image[y0:y1, x0:x1])
    box = (left - x0, top - y0, right - x0, bottom - y0)
    rough = np.zeros(crop.shape[:2], np.uint8)
    rough[box[1]:box[3], box[0]:box[2]] = 255

    framed = crop.copy()
    line = max(1, max(crop.shape) // 400)
    cv2.rectangle(framed, box[:2], (box[2] - 1, box[3] - 1), (255, 0, 255), line)
    panels = [framed]
    sam = segmentation.MobileSam(os.path.join(ROOT, "krita_plugin", "object_select", "models"))
    for name, method in (("AI", lambda: sam.segment(crop, box)), ("GrabCut", lambda: segmentation.grabcut(crop, rough))):
        start = time.time()
        try:
            mask = method()
        except (segmentation.ObjectNotFound, segmentation.NoBackground) as error:
            print("{}: {}".format(name, type(error).__name__))
            mask = np.zeros(crop.shape[:2], np.uint8)
        else:
            print("{}: {:.1f} % of the box selected, {:.2f} s".format(
                name, 100 * (mask > 127).sum() / ((box[2] - box[0]) * (box[3] - box[1])), time.time() - start))
        alpha = mask[:, :, None] / 255.0
        panels.append((crop * alpha + np.array((255, 0, 255)) * (1 - alpha)).astype(np.uint8))
    gap = np.full((crop.shape[0], 12, 3), 255, np.uint8)
    cv2.imencode(".png", np.hstack([panels[0], gap, panels[1], gap, panels[2]]))[1].tofile(options["out"])
    print("Rough selection | AI | GrabCut ->", options["out"])
    return True


def draw_panel(options):
    import panel_image
    return panel_image.draw(options)


def import_release(options):
    """Installs a release zip into a temporary folder with Krita's importer, and returns the plugins folder."""
    from plugin_importer.plugin_downloader import download_plugin
    from plugin_importer.plugin_importer import PluginImporter

    path = options["zip"]
    if path.startswith("https://"):  # like "Import Python Plugin from Web"
        path = download_plugin(url=path, dest_dir=options["folder"])
    imported = PluginImporter(path, options["folder"], lambda plugin: True).import_all()
    if [plugin["name"] for plugin in imported] != ["object_select"]:
        raise ValueError("Krita imported {}".format(imported))
    if not os.path.isfile(os.path.join(options["folder"], "actions", "object_select.action")):
        raise ValueError("Krita did not import the shortcuts")
    return os.path.join(options["folder"], "pykrita")


def __main__(_args=None):
    options = json.loads(os.environ["OBJECT_SELECT_TASK"])
    with open(options["output"], "w", encoding="utf-8") as output:
        sys.stdout = sys.stderr = output
        success = False
        try:
            # Krita may have loaded the installed version: use the one from this repository instead.
            for name in [n for n in sys.modules if n.split(".")[0] == "object_select"]:
                del sys.modules[name]
            plugins = import_release(options) if options.get("zip") else os.path.join(ROOT, "krita_plugin")
            sys.path[:0] = [plugins, os.path.join(plugins, "object_select", "libs")]
            success = {"tests": run_tests, "segment": segment, "panel": draw_panel}[options["task"]](options)
        except Exception:
            traceback.print_exc()
        print("\nSUCCESS" if success else "\nFAILURE")
        output.flush()
        sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__
