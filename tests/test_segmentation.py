"""Both methods on simple drawn images. Run with: python tools/run_tests.py"""
import os
import unittest
from unittest import mock

import cv2
import numpy as np
from object_select import segmentation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(os.path.dirname(segmentation.__file__), "models")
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

    def test_nothing_outside_the_selection(self):
        for factor in (1, 11):  # 11: reduced a lot, then enlarged
            with self.subTest(factor=factor):
                image, _, rough, _ = scene(factor)
                rough[:, 195 * factor + 2:] = 0  # cuts the side of the disc
                mask = segmentation.grabcut(image, rough)
                self.assertGreater((mask > 127).sum(), 0)
                self.assertFalse(mask[rough == 0].any())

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
        cls.sam = segmentation.MobileSam(MODELS)

    def test_finds_the_object(self):
        for factor in (1, 5):
            with self.subTest(factor=factor):
                image, truth, _, box = scene(factor)
                mask = self.sam.segment(image, box)
                self.assertEqual((mask.shape, mask.dtype), (truth.shape, np.uint8))
                self.assertGreater(overlap(mask, truth), 0.95)

    def test_no_telemetry(self):
        with mock.patch("onnxruntime.disable_telemetry_events") as disable, mock.patch("onnxruntime.InferenceSession"):
            segmentation.MobileSam(MODELS)
        disable.assert_called_once_with()

    def test_tall_image(self):
        image, truth, _, box = scene()
        turned = np.ascontiguousarray(np.rot90(image))  # x, y -> y, width - x
        mask = self.sam.segment(turned, (box[1], 300 - box[2], box[3], 300 - box[0]))
        self.assertGreater(overlap(mask, np.rot90(truth)), 0.95)

    def test_no_crumbs_far_from_the_object(self):
        # First panel of the README image: the dashes of the drawn frame used to be selected with the mushroom.
        data = np.fromfile(os.path.join(ROOT, "docs", "images", "steps.png"), np.uint8)
        image = np.ascontiguousarray(cv2.imdecode(data, cv2.IMREAD_COLOR)[78:498, 60:508])
        mask = self.sam.segment(image, (60, 28, 396, 398))
        self.assertEqual(cv2.connectedComponents((mask > 127).astype(np.uint8))[0] - 1, 1)


class CrumbsTest(unittest.TestCase):
    def test_keeps_real_parts_and_drops_crumbs(self):
        found = np.zeros((300, 300), bool)
        found[20:120, 20:120] = True    # the object: 10000 px
        found[200:220, 200:220] = True  # a separate part: 400 px
        found[250:254, 20:25] = True    # a crumb: 20 px
        expected = found.copy()
        expected[250:254, 20:25] = False
        self.assertTrue((segmentation._drop_crumbs(found) == expected).all())

    def test_nothing_found(self):
        with self.assertRaises(segmentation.ObjectNotFound):
            segmentation._drop_crumbs(np.zeros((10, 10), bool))
