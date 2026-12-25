"""Adjusting a selection: the mask, the window and real Krita documents. Run with: python tools/run_tests.py"""
import types
import unittest
from unittest import mock

import cv2
import numpy as np
from krita import Krita, Selection
from object_select import adjust, docker, extension, segmentation
from object_select.adjust import NO_CHANGE, Settings
from PyQt5.QtCore import QByteArray, QPoint, QRect
from PyQt5.QtWidgets import QDialog

W, H = 1200, 900


def square(size=300, left=100, right=200):
    mask = np.zeros((size, size), np.uint8)
    mask[left:right, left:right] = 255
    return mask


class MaskTest(unittest.TestCase):
    def test_no_change(self):
        mask = np.random.default_rng(1).integers(0, 256, (50, 60), np.uint8)
        self.assertTrue(np.array_equal(segmentation.adjust(mask, 0, 0, 0, 0), mask))

    def test_grow_and_shrink(self):
        for grow in (1, 7, 35, -1, -7, -35):
            with self.subTest(grow=grow):
                row = segmentation.adjust(square(), grow, 0, 0, 0)[150]
                self.assertEqual((row > 0).sum(), 100 + 2 * grow)

    def test_grow_is_round(self):
        mask = np.zeros((301, 301), np.uint8)
        mask[150, 150] = 255
        y, x = np.nonzero(segmentation.adjust(mask, 100, 0, 0, 0))
        distances = np.hypot(y - 150, x - 150)
        self.assertLess(distances.max(), 104)
        self.assertGreater(len(x) / (np.pi * 100 ** 2), 0.95)

    def test_the_edge_of_the_image_is_not_an_edge(self):
        everything = np.full((80, 80), 255, np.uint8)
        self.assertTrue((segmentation.adjust(everything, -20, 20, 20, 0) == 255).all())

    def test_smooth(self):
        mask = square()
        mask[95:100, 148:152] = 255  # a bump
        smooth = segmentation.adjust(mask, 0, 30, 0, 0)
        self.assertLess(smooth[96, 150], 128)
        self.assertLess(smooth[101, 101], 128)  # rounded corner
        self.assertTrue((smooth[110:190, 110:190] == 255).all())
        column = smooth[:, 170]
        self.assertLess(((column > 5) & (column < 250)).sum(), 8)  # still a hard edge

    def test_feather_and_contrast(self):
        def soft(*settings):
            row = segmentation.adjust(square(), *settings)[150, :150]
            self.assertLess(abs(int(np.searchsorted(row, 128)) - 100), 2)  # the edge stays in place
            return ((row > 5) & (row < 250)).sum()

        self.assertGreater(soft(0, 0, 20, 0), 25)
        self.assertLess(soft(0, 0, 20, 80), 10)

    def test_preview_scale(self):
        settings = (30, 20, 20, 30)
        full = segmentation.adjust(square(600, 200, 400), *settings)
        small = segmentation.adjust(square(150, 50, 100), *settings, scale=0.25)
        reduced = cv2.resize(full, (150, 150), interpolation=cv2.INTER_AREA)
        self.assertLess(np.abs(small.astype(int) - reduced).mean(), 3)


class DocumentTest(unittest.TestCase):
    def document(self, *rect):
        doc = Krita.instance().createDocument(W, H, "test", "RGBA", "U8", "", 72.0)
        self.addCleanup(doc.close)
        self.addCleanup(doc.setModified, False)
        layer = doc.createNode("paint", "paintlayer")
        doc.rootNode().addChildNode(layer, None)
        layer.setPixelData(QByteArray(bytes((200, 120, 40, 255)) * (W * H)), 0, 0, W, H)
        doc.refreshProjection()
        doc.waitForDone()
        if rect:
            selection = Selection()
            selection.select(*rect, 255)
            doc.setSelection(selection)
        return doc

    @staticmethod
    def selected(doc):
        return np.frombuffer(bytes(doc.selection().pixelData(0, 0, W, H)), np.uint8).reshape(H, W)

    def run_dialog(self, doc, settings, answer=QDialog.Accepted):
        def exec_(dialog):
            for box, value in zip(dialog.boxes, settings):
                box.setValue(value)
            dialog.update_preview()
            return answer

        krita = types.SimpleNamespace(instance=lambda: types.SimpleNamespace(activeDocument=lambda: doc))
        with mock.patch.object(adjust, "Krita", krita), mock.patch.object(adjust.AdjustDialog, "exec_", exec_):
            return adjust.adjust_selection()

    def test_apply(self):
        doc = self.document(300, 200, 400, 300)
        self.assertIn("Selection adjusted", self.run_dialog(doc, (25, 0, 0, 0)))
        found = self.selected(doc) > 127
        self.assertEqual((found[350].sum(), found[:, 500].sum()), (450, 350))
        self.assertIn("Selection adjusted", self.run_dialog(doc, (-25, 0, 0, 0)))
        found = self.selected(doc) > 127
        self.assertEqual((found[350].sum(), found[:, 500].sum()), (400, 300))

    def test_same_result_as_on_the_whole_image(self):
        for rect in ((300, 200, 400, 300), (0, 0, 200, 150), (-50, 700, 300, 400)):  # also on the edges
            with self.subTest(rect=rect):
                doc = self.document(*rect)
                before = self.selected(doc)
                settings = (-20, 30, 40, 20)
                self.run_dialog(doc, settings)
                difference = np.abs(self.selected(doc).astype(int) - segmentation.adjust(before, *settings))
                self.assertLessEqual(difference.max(), 1)

    def test_nothing_changes(self):
        doc = self.document(300, 200, 40, 40)
        before = self.selected(doc)
        self.assertIsNone(self.run_dialog(doc, (25, 0, 0, 0), QDialog.Rejected))
        self.assertIsNone(self.run_dialog(doc, NO_CHANGE))
        self.assertIn("Nothing is left", self.run_dialog(doc, (-60, 0, 0, 0)))
        self.assertTrue(np.array_equal(self.selected(doc), before))

    def test_errors(self):
        self.assertIn("No document", self.run_dialog(None, NO_CHANGE))
        self.assertIn("First draw a selection", self.run_dialog(self.document(), NO_CHANGE))

    def test_preview(self):
        adjustment = adjust.Adjustment(self.document(300, 200, 400, 300))
        dialog = adjust.AdjustDialog(adjustment)

        def is_red(x, y):  # position in the document
            view, image = dialog._view(), dialog.preview._image
            scale = adjustment.scale(view)
            color = image.pixelColor(int((x - view.x()) * scale), int((y - view.y()) * scale))
            return color.red() > color.blue()

        self.assertFalse(is_red(500, 350))
        self.assertTrue(is_red(285, 350))
        dialog.boxes[0].setValue(30)
        dialog.update_preview()
        self.assertFalse(is_red(285, 350))

        dialog._zoom(0.1, 0.5)  # at full size, on the left edge
        self.assertEqual(dialog.preview._image.size(), adjust.PREVIEW_SIZE)
        self.assertFalse(is_red(275, 350))
        self.assertTrue(is_red(265, 350))
        dialog._zoom(0.5, 0.5)
        self.assertTrue(dialog._view().contains(adjustment.bounds))

        dialog.reset_button.click()
        self.assertEqual(dialog.settings(), NO_CHANGE)

    def test_views_stay_in_the_image(self):
        image = QRect(0, 0, W, H)
        for rect in ((0, 0, W, H), (0, 0, 10, 10), (W - 10, H - 10, 10, 10)):
            adjustment = adjust.Adjustment(self.document(*rect))
            for settings in (NO_CHANGE, Settings(100, 100, 100, 100), Settings(-100, 0, 0, 0)):
                views = [adjustment.whole_view(settings)]
                views += [adjustment.close_view(QPoint(*point)) for point in ((0, 0), (W, H))]
                for view in views:
                    self.assertTrue(image.contains(view))
                    adjustment.preview(view, settings)


class PanelTest(unittest.TestCase):
    def test_button(self):
        app = types.SimpleNamespace(icon=Krita.instance().icon, readSetting=lambda _group, _name, default: default)
        krita = types.SimpleNamespace(instance=lambda: app)
        with mock.patch.object(docker, "Krita", krita), mock.patch.object(extension, "Krita", krita):
            panel = docker.ObjectSelectDocker(run=None)
            hint = panel.status.text()
            for message, expected in ((None, hint), ("Nothing is left", "Nothing is left")):
                with mock.patch.object(docker, "adjust_selection", return_value=message):
                    panel.adjust_button.click()
                self.assertEqual(panel.status.text(), expected)
