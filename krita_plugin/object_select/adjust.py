"""Adjusts the current selection (grow, smooth, feather, contrast) in a window with a preview."""
from collections import namedtuple

from krita import Krita
from PyQt5.QtCore import QPoint, QRect, QSize, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QImage, QPainter
from PyQt5.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QGridLayout, QLabel, QSlider, QSpinBox,
                             QVBoxLayout, QWidget)

from .extension import MARGIN, UserError, load_segmentation, new_selection, paint_on_grey, read_selection, \
    visible_selection
from .texts import tr

PREVIEW_SIZE = QSize(480, 360)
OUTSIDE = QColor(255, 0, 0)  # shown over what is not selected
OUTSIDE_OPACITY = 0.6
LARGEST = 100  # pixels
PREVIEW_DELAY = 30  # milliseconds: one preview for several moves of a slider

Settings = namedtuple("Settings", "grow smooth feather contrast")
NO_CHANGE = Settings(0, 0, 0, 0)


def adjust_selection(parent=None):
    """Opens the window, and changes the selection if the user agrees. Returns the message to show, or None."""
    try:
        doc = Krita.instance().activeDocument()
        visible_selection(doc)
        dialog = AdjustDialog(_with_wait_cursor(Adjustment, doc), parent)
        try:
            if dialog.exec_() != QDialog.Accepted or dialog.settings() == NO_CHANGE:
                return None
            _with_wait_cursor(dialog.adjustment.apply, dialog.settings())
        finally:
            dialog.deleteLater()  # it keeps a copy of the image
        return tr("Selection adjusted. Undo to go back.")
    except UserError as error:
        return str(error)
    except Exception as error:
        return tr("Object Select failed: {}").format(error)


def _with_wait_cursor(function, *args):
    QApplication.setOverrideCursor(Qt.WaitCursor)
    try:
        return function(*args)
    finally:
        QApplication.restoreOverrideCursor()


class Adjustment:
    """The selection of a document and the image around it. Changes nothing before ``apply``."""

    def __init__(self, doc):
        self._doc = doc
        self._segmentation = load_segmentation()
        self._image_rect = QRect(0, 0, doc.width(), doc.height())
        self.bounds = QRect(*visible_selection(doc)) & self._image_rect
        largest = self._segmentation.adjust_reach(LARGEST, LARGEST, LARGEST)
        self._area = self._around(self.bounds, max(largest, self._margin()))
        area = self._area.getRect()
        self._mask = read_selection(doc, area)
        self._projection = doc.projection(*area)

    def _around(self, rect, distance):
        return rect.adjusted(-distance, -distance, distance, distance) & self._image_rect

    def _margin(self):
        return int(max(self.bounds.width(), self.bounds.height()) * MARGIN) + 2

    def _reach(self, settings):
        return self._segmentation.adjust_reach(settings.grow, settings.smooth, settings.feather)

    def _compute(self, rect, settings, scale=1.0):
        """The new mask in a part of the document, reduced by ``scale``."""
        import cv2

        # With what is around: it changes the result near the edges.
        area = self._around(rect, self._reach(settings)) & self._area
        inside = area.translated(-self._area.topLeft())
        mask = self._mask[inside.top():inside.top() + inside.height(), inside.left():inside.left() + inside.width()]
        if scale < 1:
            size = (max(1, round(area.width() * scale)), max(1, round(area.height() * scale)))
            mask = cv2.resize(mask, size, interpolation=cv2.INTER_AREA)
        mask = self._segmentation.adjust(mask, *settings, scale=scale)
        left, top = (round(v * scale) for v in (rect.left() - area.left(), rect.top() - area.top()))
        width, height = (max(1, round(v * scale)) for v in (rect.width(), rect.height()))
        return mask[top:top + height, left:left + width]

    def whole_view(self, settings):
        """Part of the document to show so that the new selection fits in it."""
        margin = self._margin()
        while margin < max(0, settings.grow) + settings.feather:
            margin *= 2  # by steps: the image must not move with each move of a slider
        return self._around(self.bounds, margin) & self._area

    def close_view(self, center):
        """Part of the document that fills the preview at full size, as close as possible to ``center``."""
        whole = self.whole_view(NO_CHANGE)
        rect = QRect(QPoint(0, 0), PREVIEW_SIZE.boundedTo(whole.size()))
        rect.moveCenter(center)
        rect.moveLeft(max(whole.left(), min(rect.left(), whole.right() + 1 - rect.width())))
        rect.moveTop(max(whole.top(), min(rect.top(), whole.bottom() + 1 - rect.height())))
        return rect

    @staticmethod
    def scale(view):
        return min(1.0, PREVIEW_SIZE.width() / view.width(), PREVIEW_SIZE.height() / view.height())

    def preview(self, view, settings):
        """The image with what is not selected in red."""
        mask = self._compute(view, settings, self.scale(view))
        height, width = mask.shape
        # Alpha8 and not Grayscale8: these values are an opacity.
        opacity = ((255 - mask) * OUTSIDE_OPACITY).astype("uint8").tobytes()  # kept in a variable: QImage does not copy it
        alpha = QImage(opacity, width, height, width, QImage.Format_Alpha8)
        outside = QImage(width, height, QImage.Format_ARGB32_Premultiplied)
        outside.fill(OUTSIDE)
        painter = QPainter(outside)
        painter.setCompositionMode(QPainter.CompositionMode_DestinationIn)
        painter.drawImage(0, 0, alpha)
        painter.end()

        part = self._projection.copy(view.translated(-self._area.topLeft()))
        image = paint_on_grey(part.scaled(width, height, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        painter = QPainter(image)
        painter.drawImage(0, 0, outside)
        painter.end()
        return image

    def apply(self, settings):
        """Replaces the selection, in one step for Undo."""
        area = self._around(self.bounds, self._reach(settings)) & self._area
        mask = self._compute(area, settings)
        if not mask.any():
            raise UserError(tr("Nothing is left of the selection with these settings. It has not changed."))
        self._doc.setSelection(new_selection(self._doc, mask, area.getRect()))
        self._doc.refreshProjection()


class Preview(QWidget):
    clicked = pyqtSignal(float, float)  # position in the image, from 0 to 1

    def __init__(self):
        super().__init__()
        self.setFixedSize(PREVIEW_SIZE)
        self.setCursor(Qt.PointingHandCursor)
        self._image = QImage()

    def show_image(self, image):
        self._image = image
        self.update()

    def _place(self):
        """Where the image is drawn: in the middle, as large as possible."""
        rect = QRect(QPoint(0, 0), self._image.size().scaled(self.size(), Qt.KeepAspectRatio))
        rect.moveCenter(self.rect().center())
        return rect

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawImage(self._place(), self._image)
        painter.end()

    def mousePressEvent(self, event):
        place = self._place()
        if event.button() == Qt.LeftButton and place.contains(event.pos()):
            position = event.pos() - place.topLeft()
            self.clicked.emit(position.x() / place.width(), position.y() / place.height())


class AdjustDialog(QDialog):
    def __init__(self, adjustment, parent=None):
        super().__init__(parent)
        self.adjustment = adjustment
        self._center = None  # of the part shown at full size, or None for the whole object
        self.setWindowTitle(tr("Adjust the selection"))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        rows = QVBoxLayout(self)
        rows.setSizeConstraint(QVBoxLayout.SetFixedSize)

        self.preview = Preview()
        self.preview.clicked.connect(self._zoom)
        rows.addWidget(self.preview)
        self.hint = QLabel()
        rows.addWidget(self.hint)

        grid = QGridLayout()
        self.boxes = []
        for lowest, highest, unit, text, tooltip in (
                (-LARGEST, LARGEST, " px", tr("Grow / shrink"),
                 tr("Right: adds pixels all around. Left: removes some, for example to hide a line of background.")),
                (0, LARGEST, " px", tr("Smooth"), tr("Removes bumps and rounds the corners.")),
                (0, LARGEST, " px", tr("Feather"), tr("Makes the edge soft.")),
                (0, 100, " %", tr("Contrast"), tr("Makes a soft edge harder."))):
            label, slider, box = QLabel(text), QSlider(Qt.Horizontal), QSpinBox()
            box.setSuffix(unit)
            for widget in (slider, box):
                widget.setRange(lowest, highest)
            slider.valueChanged.connect(box.setValue)
            box.valueChanged.connect(slider.setValue)
            box.valueChanged.connect(lambda _value: self._timer.start())
            for column, widget in enumerate((label, slider, box)):
                widget.setToolTip(tooltip)
                grid.addWidget(widget, len(self.boxes), column)
            self.boxes.append(box)
        rows.addLayout(grid)

        buttons = QDialogButtonBox()
        self.apply_button = buttons.addButton(tr("Apply"), QDialogButtonBox.AcceptRole)
        self.apply_button.setDefault(True)
        buttons.addButton(tr("Cancel"), QDialogButtonBox.RejectRole)
        self.reset_button = buttons.addButton(tr("Reset"), QDialogButtonBox.ResetRole)
        self.reset_button.clicked.connect(self._reset)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        rows.addWidget(buttons)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(PREVIEW_DELAY)
        self._timer.timeout.connect(self.update_preview)
        self.update_preview()

    def settings(self):
        return Settings(*(box.value() for box in self.boxes))

    def _reset(self):
        for box, value in zip(self.boxes, NO_CHANGE):
            box.setValue(value)

    def _view(self):
        if self._center is None:
            return self.adjustment.whole_view(self.settings())
        return self.adjustment.close_view(self._center)

    def _zoom(self, x, y):
        view = self._view()
        if self._center is not None:
            self._center = None
        elif self.adjustment.scale(view) < 1:
            self._center = view.topLeft() + QPoint(int(x * view.width()), int(y * view.height()))
        self.update_preview()

    def update_preview(self):
        view = self._view()
        self.preview.show_image(self.adjustment.preview(view, self.settings()))
        if self._center is not None:
            self.hint.setText(tr("Red: not selected. Click the image to see all of it."))
        elif self.adjustment.scale(view) < 1:
            self.hint.setText(tr("Red: not selected. Click the image to see it at full size."))
        else:
            self.hint.setText(tr("Red: not selected."))
