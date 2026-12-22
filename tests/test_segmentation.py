"""Tests that run without Krita: python -m unittest discover -s tests -v

They need the Python version Krita uses (3.13) and the installed libraries:
set OBJECT_SELECT_INSTALL to an installed object_select folder, by default the one in Krita.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.environ.get("OBJECT_SELECT_INSTALL") or os.path.join(
    os.environ.get("APPDATA", ""), "krita", "pykrita", "object_select")
sys.path[:0] = [os.path.join(ROOT, "krita_plugin", "object_select"), os.path.join(INSTALL, "libs")]

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import segmentation  # noqa: E402

CENTER, RADIUS = (150, 110), 60


def scene(factor=1):
    """A red disc on a noisy blue background, its exact mask and a rough rectangle around it."""
    w, h = 300 * factor, 220 * factor
    center, radius = (CENTER[0] * factor, CENTER[1] * factor), RADIUS * factor
    noise = np.random.default_rng(1).integers(0, 25, (h, w, 3), np.uint8)
    image = np.full((h, w, 3), (150, 90, 40), np.uint8) + noise
    truth = np.zeros((h, w), np.uint8)
    cv2.circle(truth, center, radius, 255, -1)
    image[truth > 0] = (40, 50, 210)
    box = tuple(v * factor for v in (80, 40, 220, 180))
    rough = np.zeros((h, w), np.uint8)
    rough[box[1]:box[3], box[0]:box[2]] = 255
    return image, truth, rough, box


def overlap(mask, truth):
    a, b = mask > 127, truth > 127
    return (a & b).sum() / (a | b).sum()


class GrabCutTest(unittest.TestCase):
    def test_finds_the_object(self):
        image, truth, rough, _ = scene()
        mask = segmentation.grabcut(image, rough)
        self.assertEqual((mask.shape, mask.dtype), (truth.shape, np.uint8))
        self.assertGreater(overlap(mask, truth), 0.97)

    def test_large_image_keeps_a_sharp_edge(self):
        image, truth, rough, _ = scene(8)
        mask = segmentation.grabcut(image, rough)
        self.assertGreater(overlap(mask, truth), 0.97)
        row = mask[CENTER[1] * 8]
        self.assertLessEqual(((row > 0) & (row < 255)).sum(), 6)

    def test_keeps_only_the_largest_part(self):
        image, truth, rough, _ = scene()
        cv2.circle(image, (90, 50), 5, (40, 50, 210), -1)
        self.assertEqual(segmentation.grabcut(image, rough)[50, 90], 0)

    def test_selection_without_background(self):
        image, _, rough, _ = scene()
        with self.assertRaises(segmentation.NoBackground):
            segmentation.grabcut(image, np.full_like(rough, 255))

    def test_faint_selection(self):
        image, _, rough, _ = scene()
        with self.assertRaises(segmentation.ObjectNotFound):
            segmentation.grabcut(image, np.full_like(rough, 50))


class MobileSamTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sam = segmentation.MobileSam(os.path.join(INSTALL, "models"))

    def test_finds_the_object(self):
        for factor in (1, 5):
            with self.subTest(factor=factor):
                image, truth, _, box = scene(factor)
                mask = self.sam.segment(image, box)
                self.assertEqual((mask.shape, mask.dtype), (truth.shape, np.uint8))
                self.assertGreater(overlap(mask, truth), 0.95)

    def test_tall_image(self):
        image, truth, _, box = scene()
        turned = np.ascontiguousarray(np.rot90(image))  # x, y -> y, width - x
        mask = self.sam.segment(turned, (box[1], 300 - box[2], box[3], 300 - box[0]))
        self.assertGreater(overlap(mask, np.rot90(truth)), 0.95)


if __name__ == "__main__":
    unittest.main()
