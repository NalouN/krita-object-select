"""Krita side: menu actions, reading the image and the selection, writing the new selection."""
import os
import sys

from krita import Extension, Krita, Selection
from PyQt5.QtCore import QByteArray, Qt
from PyQt5.QtGui import QColor, QImage, QPainter
from PyQt5.QtWidgets import QApplication, QMessageBox

from .texts import tr

HERE = os.path.dirname(__file__)
LIBS_DIR = os.path.join(HERE, "libs")      # filled by install.ps1
MODELS_DIR = os.path.join(HERE, "models")  # filled by install.ps1

MARGIN = 0.15  # background kept around the selection, relative to its largest side
MIN_SIZE = 4   # smallest usable selection, in pixels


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
        for name, text, method in (
            ("object_select_ai", tr("Object Select (AI)"), self._select_ai),
            ("object_select_grabcut", tr("Object Select (GrabCut)"), self._select_grabcut),
        ):
            action = window.createAction(name, text, "tools/scripts")
            action.triggered.connect(lambda _checked=False, method=method: self._run(method))

    def _run(self, method):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            message = self._refine(method)
        finally:
            QApplication.restoreOverrideCursor()
        if message:
            QMessageBox.information(None, "Object Select", message)

    def _refine(self, method):
        """Replaces the selection. Returns the message to show if it could not."""
        try:
            doc = Krita.instance().activeDocument()
            area = _work_area(doc)
            segmentation = _load_segmentation()
            try:
                mask = method(segmentation, doc, area)
            except segmentation.ObjectNotFound:
                raise UserError(tr("No object found. Try a selection that fits the object more closely."))
            except segmentation.NoBackground:
                raise UserError(tr("GrabCut needs some background around the object. "
                                   "Draw a smaller selection, or use the AI version."))
            selection = Selection()
            selection.setPixelData(QByteArray(mask.tobytes()), *area)
            doc.setSelection(selection)
            doc.refreshProjection()
        except UserError as error:
            return str(error)
        except Exception as error:
            return tr("Object Select failed: {}").format(error)
        return None

    def _select_grabcut(self, segmentation, doc, area):
        return segmentation.grabcut(_read_image(doc, area), _read_selection(doc, area))

    def _select_ai(self, segmentation, doc, area):
        if self._sam is None:
            for name in (segmentation.ENCODER_FILE, segmentation.DECODER_FILE):
                if not os.path.isfile(os.path.join(MODELS_DIR, name)):
                    raise UserError(tr("The AI model is missing: {}\nRun Install.bat again.").format(name))
            try:
                self._sam = segmentation.MobileSam(MODELS_DIR)
            except ImportError as error:
                raise _library_error(error)
        x, y, width, height = area
        selection = doc.selection()
        left, top = selection.x() - x, selection.y() - y
        box = (max(0, left), max(0, top),
               min(width, left + selection.width()), min(height, top + selection.height()))
        return self._sam.segment(_read_image(doc, area), box)


def _load_segmentation():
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
                        "Run Install.bat again.\n\n{}").format(error))


def _work_area(doc):
    """(x, y, width, height) of the selection plus a margin, inside the document."""
    if doc is None:
        raise UserError(tr("No document is open."))
    selection = doc.selection()
    if selection is not None:
        x, y, width, height = selection.x(), selection.y(), selection.width(), selection.height()
        visible_width = min(doc.width(), x + width) - max(0, x)
        visible_height = min(doc.height(), y + height) - max(0, y)
        if visible_width >= MIN_SIZE and visible_height >= MIN_SIZE:
            margin = int(max(width, height) * MARGIN) + 2
            left, top = max(0, x - margin), max(0, y - margin)
            return (left, top,
                    min(doc.width(), x + width + margin) - left,
                    min(doc.height(), y + height + margin) - top)
    raise UserError(tr("First draw a selection (rectangle or lasso) around the object."))


def _read_image(doc, area):
    """The visible image as a BGR array. Krita converts it to 8-bit sRGB, whatever the document uses."""
    import numpy as np

    # On grey rather than black: a dark object on a transparent layer must stay visible.
    image = QImage(area[2], area[3], QImage.Format_RGB32)
    image.fill(QColor(128, 128, 128))
    painter = QPainter(image)
    painter.drawImage(0, 0, doc.projection(*area))
    painter.end()

    pixels = image.constBits()
    pixels.setsize(image.sizeInBytes())
    bgrx = np.frombuffer(pixels.asstring(image.sizeInBytes()), np.uint8).reshape(area[3], area[2], 4)
    return np.ascontiguousarray(bgrx[:, :, :3])


def _read_selection(doc, area):
    import numpy as np

    data = bytes(doc.selection().pixelData(*area))
    return np.frombuffer(data, np.uint8).reshape(area[3], area[2])
