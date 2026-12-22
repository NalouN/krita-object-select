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

    def refine(self, doc, method, layer=None, layers="all", to_mask=True):
        # Without a window, Krita has no active document: give it ours.
        krita = types.SimpleNamespace(instance=lambda: types.SimpleNamespace(
            activeDocument=lambda: doc, readSetting=lambda _group, _name, _default: layers))
        with mock.patch.object(extension, "Krita", krita):
            if layer is None:
                return self.plugin._refine(method)
            # Same for the active layer.
            with mock.patch.object(type(doc), "activeNode", lambda _doc: layer):
                return self.plugin._refine(method, to_mask)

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

    def test_mask(self):
        doc, disc = self.document()
        layer = doc.nodeByName("paint")
        self.select(doc, 160, 80, 280, 280)
        self.assertIsNone(self.refine(doc, self.plugin._select_ai, layer))
        doc.waitForDone()
        self.assertEqual([node.type() for node in layer.childNodes()], ["transparencymask"])
        self.assertIsNone(doc.selection())
        image = doc.projection(0, 0, W, H)
        self.assertEqual((image.pixelColor(300, 220).alpha(), image.pixelColor(170, 90).alpha()), (255, 0))

        # Again with the mask itself as the active layer: the new one goes next to it, not inside.
        self.select(doc, 160, 80, 280, 280)
        self.assertIsNone(self.refine(doc, self.plugin._select_ai, layer.childNodes()[0]))
        doc.waitForDone()
        self.assertEqual(len(layer.childNodes()), 2)

    def test_mask_by_colour(self):
        doc, _ = self.document()
        layer = doc.nodeByName("paint")
        self.select(doc, 160, 80, 280, 280)
        self.assertIsNone(self.refine(doc, self.plugin._select_grabcut, layer))
        doc.waitForDone()
        image = doc.projection(0, 0, W, H)
        self.assertEqual((image.pixelColor(300, 220).alpha(), image.pixelColor(170, 90).alpha()), (255, 0))

    def test_run_uses_the_method(self):
        with mock.patch.object(self.plugin, "_refine", lambda method, to_mask: (method, to_mask)):
            for item in extension.ACTIONS:
                self.assertEqual(self.plugin.run(item.method, item.to_mask),
                                 (getattr(self.plugin, "_select_" + item.method), item.to_mask))

    def test_mask_without_a_layer(self):
        doc, _ = self.document()
        self.select(doc, 160, 80, 280, 280)
        self.assertIn("First click a layer", self.refine(doc, self.plugin._select_ai, doc.rootNode()))
        self.assertIsNotNone(doc.selection())

    def layered_document(self):
        """From bottom to top: background, group (disc on the left, disc on the right), and a cover that hides all."""
        doc = Krita.instance().createDocument(W, H, "test", "RGBA", "U8", "", 72.0)
        self.addCleanup(doc.close)
        self.addCleanup(doc.setModified, False)
        root = doc.rootNode()
        for node in root.childNodes():
            node.remove()
        group = doc.createNode("group", "grouplayer")
        discs = {}

        def paint(name, parent, color, center=None):
            pixels = np.zeros((H, W, 4), np.uint8)
            if center:
                area = np.zeros((H, W), np.uint8)
                cv2.circle(area, center, 80, 255, -1)
                discs[name] = area > 0
                pixels[area > 0] = color
            else:
                pixels[:] = color
            node = doc.createNode(name, "paintlayer")
            parent.addChildNode(node, None)
            node.setPixelData(QByteArray(pixels.tobytes()), 0, 0, W, H)

        paint("background", root, (150, 90, 40, 255))
        root.addChildNode(group, None)
        paint("left", group, (40, 50, 210, 255), (180, 220))
        paint("right", group, (40, 210, 50, 255), (420, 220))
        paint("cover", root, (90, 90, 90, 255))
        doc.refreshProjection()
        doc.waitForDone()
        return doc, discs

    def colors(self, doc, layer, layers):
        """What the plugin sees on the left disc, the right disc and the background."""
        krita = types.SimpleNamespace(
            instance=lambda: types.SimpleNamespace(readSetting=lambda _group, _name, _default: layers))
        with mock.patch.object(extension, "Krita", krita), \
                mock.patch.object(type(doc), "activeNode", lambda _doc: doc.nodeByName(layer)):
            image = extension._read_image(doc, (0, 0, W, H))
        return [tuple(int(v) for v in image[220, x]) for x in (180, 420, 20)]

    def test_layers_choice(self):
        doc, _ = self.layered_document()
        red, green, blue, cover, empty = (40, 50, 210), (40, 210, 50), (150, 90, 40), (90, 90, 90), (128, 128, 128)
        self.assertEqual(self.colors(doc, "right", "all"), [cover] * 3)
        self.assertEqual(self.colors(doc, "right", "current"), [empty, green, empty])
        self.assertEqual(self.colors(doc, "right", "below"), [red, green, blue])
        self.assertEqual(self.colors(doc, "left", "below"), [red, blue, blue])
        self.assertEqual(self.colors(doc, "group", "current"), [red, green, empty])
        self.assertEqual(self.colors(doc, "background", "below"), [blue] * 3)
        # The user's document is untouched, and the copies are closed.
        self.assertTrue(all(doc.nodeByName(n).visible() for n in ("background", "group", "left", "right", "cover")))
        self.assertEqual(doc.projection(0, 0, 1, 1).pixelColor(0, 0).getRgb()[:3], cover)

    def test_hidden_object_is_found_on_its_layer(self):
        doc, discs = self.layered_document()
        for method in self.each_method():
            self.select(doc, 320, 120, 200, 200)
            self.assertIsNone(self.refine(doc, method, doc.nodeByName("right"), "current", to_mask=False))
            found = self.selected(doc)
            self.assertGreater((found & discs["right"]).sum() / (found | discs["right"]).sum(), 0.97)

    def test_selection_larger_than_the_document(self):
        doc, disc = self.document()
        self.select(doc, 160, -200, 280, 560)
        self.assertIsNone(self.refine(doc, self.plugin._select_ai))
        self.assertTrue(self.selected(doc)[220, 300])

    def test_new_selection_is_exactly_the_mask(self):
        """_new_selection makes Krita redraw the outline: this must not change what is selected."""
        doc, _disc = self.document()
        mask = np.random.default_rng(2).integers(0, 256, (90, 120), np.uint8)
        for rough in ((50, 50, 200, 200), (-40, -40, W + 80, H + 80)):  # inside the document, then larger
            with self.subTest(rough=rough):
                self.select(doc, *rough)
                doc.setSelection(extension._new_selection(doc, mask, (200, 150, 120, 90)))
                pixels = np.frombuffer(bytes(doc.selection().pixelData(-50, -50, W + 100, H + 100)), np.uint8)
                expected = np.zeros((H + 100, W + 100), np.uint8)
                expected[200:290, 250:370] = mask
                self.assertTrue(np.array_equal(pixels.reshape(expected.shape), expected))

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
        self.assertIn("needs some background", self.refine(doc, self.plugin._select_grabcut))
        self.assertTrue(self.selected(doc).all())

    def test_missing_visual_cpp(self):
        doc, _ = self.document()
        self.select(doc, 160, 80, 280, 280)
        before = self.selected(doc)
        for error, expected in (
                (ImportError("DLL load failed while importing onnxruntime_pybind11_state"), extension.VISUAL_CPP),
                (ModuleNotFoundError("No module named 'onnxruntime'"), "Install the plugin again")):
            plugin = extension.ObjectSelectExtension(Krita.instance())
            with mock.patch("object_select.segmentation.MobileSam", side_effect=error):
                self.assertIn(expected, self.refine(doc, plugin._select_ai))
            self.assertTrue((self.selected(doc) == before).all())

    def test_missing_model(self):
        doc, _ = self.document()
        self.select(doc, 160, 80, 280, 280)
        plugin = extension.ObjectSelectExtension(Krita.instance())
        with mock.patch.object(extension, "MODELS_DIR", "nowhere"):
            self.assertIn("AI model is missing", self.refine(doc, plugin._select_ai))
