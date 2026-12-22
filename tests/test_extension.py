"""The plugin on real Krita documents. Run with: python tools/run_tests.py"""
import types
import unittest
from unittest import mock

import cv2
import numpy as np
from krita import Krita, Selection
from object_select import extension
from PyQt5.QtCore import QByteArray

W, H = 600, 440


class ExtensionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plugin = extension.ObjectSelectExtension(Krita.instance())
        cls.methods = {"AI": cls.plugin._select_ai, "GrabCut": cls.plugin._select_grabcut}

    def refine(self, doc, method):
        # Without a window, Krita has no active document: give it ours.
        krita = types.SimpleNamespace(instance=lambda: types.SimpleNamespace(activeDocument=lambda: doc))
        with mock.patch.object(extension, "Krita", krita):
            return self.plugin._refine(method)

    def document(self, depth="U8", transparent=False):
        """A disc on a background, or alone and nearly black on a transparent layer. Returns (document, disc)."""
        disc = np.zeros((H, W), np.uint8)
        cv2.circle(disc, (300, 220), 120, 255, -1)
        pixels = np.zeros((H, W, 4), np.uint8)
        if not transparent:
            pixels[:] = (150, 90, 40, 255)
            pixels[:, :, :3] += np.random.default_rng(1).integers(0, 25, (H, W, 3), np.uint8)
        pixels[disc > 0] = (10, 10, 10, 255) if transparent else (40, 50, 210, 255)
        if depth == "U16":
            pixels = pixels.astype(np.uint16) * 257

        doc = Krita.instance().createDocument(W, H, "test", "RGBA", depth, "", 72.0)
        self.addCleanup(doc.close)
        self.addCleanup(doc.setModified, False)
        root = doc.rootNode()
        for node in root.childNodes():
            node.remove()
        layer = doc.createNode("paint", "paintlayer")
        root.addChildNode(layer, None)
        layer.setPixelData(QByteArray(pixels.tobytes()), 0, 0, W, H)
        doc.refreshProjection()
        return doc, disc > 0

    @staticmethod
    def select(doc, x, y, width, height):
        selection = Selection()
        selection.select(x, y, width, height, 255)
        doc.setSelection(selection)

    @staticmethod
    def selected(doc):
        return np.frombuffer(bytes(doc.selection().pixelData(0, 0, W, H)), np.uint8).reshape(H, W) > 127

    def each_method(self):
        for name, method in self.methods.items():
            with self.subTest(method=name):
                yield method

    def check_disc(self, **options):
        for method in self.each_method():
            doc, disc = self.document(**options)
            self.select(doc, 160, 80, 280, 280)
            self.assertIsNone(self.refine(doc, method))
            found = self.selected(doc)
            self.assertGreater((found & disc).sum() / (found | disc).sum(), 0.97)

    def test_8_bit(self):
        self.check_disc()

    def test_16_bit(self):
        self.check_disc(depth="U16")

    def test_dark_object_on_transparent_layer(self):
        self.check_disc(transparent=True)

    def test_selection_larger_than_the_document(self):
        doc, disc = self.document()
        self.select(doc, 160, -200, 280, 560)
        self.assertIsNone(self.refine(doc, self.plugin._select_ai))
        self.assertTrue(self.selected(doc)[220, 300])

    def test_no_document(self):
        for method in self.each_method():
            self.assertIn("No document", self.refine(None, method))

    def test_no_selection(self):
        doc, _ = self.document()
        for method in self.each_method():
            self.assertIn("First draw a selection", self.refine(doc, method))

    def test_selection_outside_the_document(self):
        doc, _ = self.document()
        self.select(doc, W + 50, 10, 100, 100)
        for method in self.each_method():
            self.assertIn("First draw a selection", self.refine(doc, method))

    def test_failure_keeps_the_selection(self):
        doc, _ = self.document()
        self.select(doc, 0, 0, W, H)  # no background left for GrabCut
        self.assertIn("GrabCut needs", self.refine(doc, self.plugin._select_grabcut))
        self.assertTrue(self.selected(doc).all())

    def test_missing_model(self):
        doc, _ = self.document()
        self.select(doc, 160, 80, 280, 280)
        plugin = extension.ObjectSelectExtension(Krita.instance())
        with mock.patch.object(extension, "MODELS_DIR", "nowhere"):
            self.assertIn("AI model is missing", self.refine(doc, plugin._select_ai))
