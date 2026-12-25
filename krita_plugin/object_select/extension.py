"""Krita side: menu actions, reading the image and the selection, writing the new selection."""
import os
import sys
from collections import namedtuple

from krita import Extension, Krita, Selection
from PyQt5.QtCore import QByteArray, Qt
from PyQt5.QtGui import QColor, QImage, QPainter
from PyQt5.QtWidgets import QApplication, QMessageBox

from .texts import as_html, tr

HERE = os.path.dirname(__file__)
LIBS_DIR = os.path.join(HERE, "libs")      # both are in the release zip, or filled by
MODELS_DIR = os.path.join(HERE, "models")  # tools/setup_dev.py or install.ps1 in a git clone

MARGIN = 0.15  # background kept around the selection, relative to its largest side
MIN_SIZE = 4   # smallest usable selection, in pixels

# Needed by ONNX Runtime. Neither Windows nor Krita includes all of it.
VISUAL_CPP = "https://aka.ms/vs/17/release/vc_redist.x64.exe"


# The two ways to find the object. Each one has its ``_select_...`` method below.
AI, COLOURS = "ai", "grabcut"

# Keep the names: keyboard shortcuts and toolbars depend on them. ``icon`` is one of Krita's icons.
# Default shortcuts are in object_select.action, with the same icons.
Action = namedtuple("Action", "name method to_mask icon menu label tooltip")
ACTIONS = (
    Action("object_select_ai", AI, False, "import-as-selectionMask",
           tr("Object Select (AI)"), tr("Selection"), tr("Fit the selection to the object.")),
    Action("object_select_mask", AI, True, "transparencyMask",
           tr("Object Select: Add Mask (AI)"), tr("Mask"),
           tr("Mask the current layer with the object inside the selection.")),
    Action("object_select_grabcut", COLOURS, False, "tool_similar_selection",
           tr("Object Select (GrabCut)"), tr("GrabCut"), tr("Fit the selection to the object, by colour.")),
)


# Choices made in the panel and kept in Krita's settings: the layers the plugin looks at (also used by the shortcuts),
# and the method of the panel's buttons.
ALL_LAYERS, CURRENT_LAYER, CURRENT_AND_BELOW = "all", "current", "below"
LAYERS_SETTING = ("object_select", "layers")
METHOD_SETTING = ("object_select", "method")


def layers_setting():
    value = Krita.instance().readSetting(*LAYERS_SETTING, ALL_LAYERS)
    return value if value in (CURRENT_LAYER, CURRENT_AND_BELOW) else ALL_LAYERS


def method_setting():
    return COLOURS if Krita.instance().readSetting(*METHOD_SETTING, AI) == COLOURS else AI


class UserError(Exception):
    """Expected problem, with a message an artist can understand."""


class ObjectSelectExtension(Extension):
    def __init__(self, parent):
        super().__init__(parent)
        self._sam = None

    def setup(self):
        pass

    def createActions(self, window):
        # Action names are kept from the first version, so existing shortcuts still work.
        for item in ACTIONS:
            action = window.createAction(item.name, item.menu, "tools/scripts")
            action.setIconText(item.label)
            action.setToolTip(item.tooltip)
            action.triggered.connect(
                lambda _checked=False, item=item: self._run_from_menu(item.method, item.to_mask))

    def _run_from_menu(self, method, to_mask):
        message = self.run(method, to_mask)
        if message:
            QMessageBox.information(None, "Object Select", as_html(message))

    def run(self, method, to_mask):
        """Runs AI or COLOURS on the current document. Returns the message to show if it could not."""
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            return self._refine(getattr(self, "_select_" + method), to_mask)
        finally:
            QApplication.restoreOverrideCursor()

    def _refine(self, method, to_mask=False):
        """Replaces the selection, or turns it into a mask. Returns the message to show if it could not."""
        try:
            doc = Krita.instance().activeDocument()
            area = _work_area(doc)
            layer = _current_layer(doc) if to_mask else None
            segmentation = load_segmentation()
            try:
                mask = method(segmentation, doc, area)
            except segmentation.ObjectNotFound:
                raise UserError(tr("No object found. Try a selection that fits the object more closely."))
            except segmentation.NoBackground:
                raise UserError(tr("The colour method (GrabCut) needs some background around the object. "
                                   "Draw a smaller selection, or use the AI."))
            selection = new_selection(doc, mask, area)
            if to_mask:
                transparency_mask = doc.createTransparencyMask(tr("Object Mask"))
                transparency_mask.setSelection(selection)
                if not layer.addChildNode(transparency_mask, None):
                    raise UserError(tr("Krita could not add a mask to this layer."))
                doc.setSelection(None)  # like Krita: the selection has become the mask
            else:
                doc.setSelection(selection)
            doc.refreshProjection()
        except UserError as error:
            return str(error)
        except Exception as error:
            return tr("Object Select failed: {}").format(error)
        return None

    def _select_grabcut(self, segmentation, doc, area):
        return segmentation.grabcut(_read_image(doc, area), read_selection(doc, area))

    def _select_ai(self, segmentation, doc, area):
        if self._sam is None:
            for name in (segmentation.ENCODER_FILE, segmentation.DECODER_FILE):
                if not os.path.isfile(os.path.join(MODELS_DIR, name)):
                    raise UserError(tr("The AI model is missing: {}\nInstall the plugin again.").format(name))
            try:
                self._sam = segmentation.MobileSam(MODELS_DIR)
            except ImportError as error:
                if "DLL load failed" in str(error):  # numpy and OpenCV did load: the version of Python is right
                    raise UserError(tr("The AI needs Microsoft Visual C++, which is missing or too old on this computer. "
                                       "Install it (free), then restart Krita:\n{}\n\n"
                                       "The colour method (GrabCut) works without it.").format(VISUAL_CPP))
                raise _library_error(error)
        x, y, width, height = area
        selection = doc.selection()
        left, top = selection.x() - x, selection.y() - y
        box = (max(0, left), max(0, top),
               min(width, left + selection.width()), min(height, top + selection.height()))
        return self._sam.segment(_read_image(doc, area), box)


def load_segmentation():
    """Imports the libraries on first use, so Krita does not start slower."""
    if os.path.isdir(LIBS_DIR) and LIBS_DIR not in sys.path:
        sys.path.insert(0, LIBS_DIR)
    try:
        from . import segmentation
    except ImportError as error:
        raise _library_error(error)
    return segmentation


def _library_error(error):
    return UserError(tr("A library is missing or does not match this version of Krita. "
                        "Install the plugin again.\n\n{}").format(error))


def add_margin(x, y, width, height, image_width, image_height):
    """(x, y, width, height) of a rectangle plus some background around it, inside the image."""
    margin = int(max(width, height) * MARGIN) + 2
    left, top = max(0, x - margin), max(0, y - margin)
    return (left, top,
            min(image_width, x + width + margin) - left,
            min(image_height, y + height + margin) - top)


def visible_selection(doc):
    """(x, y, width, height) of the selection. It can go past the edges of the image."""
    if doc is None:
        raise UserError(tr("No document is open."))
    selection = doc.selection()
    if selection is not None:
        x, y, width, height = selection.x(), selection.y(), selection.width(), selection.height()
        visible_width = min(doc.width(), x + width) - max(0, x)
        visible_height = min(doc.height(), y + height) - max(0, y)
        if visible_width >= MIN_SIZE and visible_height >= MIN_SIZE:
            return x, y, width, height
    raise UserError(tr("First draw a selection (rectangle or lasso) around the object."))


def _work_area(doc):
    """(x, y, width, height) of the selection plus a margin, inside the document."""
    return add_margin(*visible_selection(doc), doc.width(), doc.height())


def new_selection(doc, mask, area):
    """The mask as a Krita selection, with an outline (the "marching ants") that Krita will draw."""
    # Krita thinks that the outline of a new Selection is up to date, even after setPixelData: it would draw nothing.
    # Only invert() marks an outline as outdated, on a selection that belongs to an image and fits in it. subtract() passes
    # this mark on, without selecting anything.
    outdated = doc.selection().duplicate()
    outdated.clear()
    outdated.select(0, 0, 1, 1, 255)
    outdated.invert()
    selection = Selection()
    selection.subtract(outdated)
    selection.setPixelData(QByteArray(mask.tobytes()), *area)
    return selection


def _current_layer(doc):
    node = doc.activeNode()
    if node is not None and node.type().endswith("mask"):
        node = node.parentNode()
    if node is None or node.parentNode() is None:  # the root has no parent
        raise UserError(tr("First click a layer in the Layers panel."))
    return node


def _projection(doc, area):
    """What the chosen layers look like, as a QImage in 8-bit sRGB, whatever the document uses."""
    layers = layers_setting()
    if layers == ALL_LAYERS:
        return doc.projection(*area)

    # Hide the other layers in a copy, so the user's document does not change. Krita shares the pixels: it is quick.
    layer = _current_layer(doc)
    copy = doc.clone()
    try:
        node = copy.nodeByUniqueID(layer.uniqueId())
        node.setVisible(True)
        while node.parentNode() is not None:
            siblings = node.parentNode().childNodes()  # from bottom to top
            position = [sibling.uniqueId() for sibling in siblings].index(node.uniqueId())
            for index, sibling in enumerate(siblings):
                if sibling.type().endswith("mask"):
                    continue  # the masks of a parent group still apply
                if index > position or (index < position and layers == CURRENT_LAYER):
                    sibling.setVisible(False)
            node = node.parentNode()
        copy.refreshProjection()
        copy.waitForDone()
        return copy.projection(*area)
    finally:
        copy.setModified(False)  # no question about saving it
        copy.close()


def paint_on_grey(projection):
    """On grey rather than black: a dark object on a transparent layer must stay visible."""
    image = QImage(projection.size(), QImage.Format_RGB32)
    image.fill(QColor(128, 128, 128))
    painter = QPainter(image)
    painter.drawImage(0, 0, projection)
    painter.end()
    return image


def _read_image(doc, area):
    """The chosen layers as a BGR array."""
    import numpy as np

    image = paint_on_grey(_projection(doc, area))
    pixels = image.constBits()
    pixels.setsize(image.sizeInBytes())
    bgrx = np.frombuffer(pixels.asstring(image.sizeInBytes()), np.uint8).reshape(area[3], area[2], 4)
    return np.ascontiguousarray(bgrx[:, :, :3])


def read_selection(doc, area):
    import numpy as np

    data = bytes(doc.selection().pixelData(*area))
    return np.frombuffer(data, np.uint8).reshape(area[3], area[2])
