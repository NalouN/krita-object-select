"""Draws the panel in an image file, in the colours of Krita's dark theme. Started by tools/render_panel.py."""
import ctypes
import os
import types

from object_select import docker, extension
from PyQt5.QtCore import QCoreApplication, QPoint, QRectF, QSize, Qt
from PyQt5.QtGui import QColor, QFont, QIcon, QImage, QPainter, QPalette
from PyQt5.QtWidgets import QApplication, QStyleFactory, QWidget

SCALE = 2  # sharp on high density screens
WIDTH, MARGIN, TITLE_HEIGHT = 300, 24, 28


def dark_palette():
    palette = QPalette()
    for roles, color in (((QPalette.Window, QPalette.Button), "#363636"), ((QPalette.Base,), "#383838"),
                         ((QPalette.Highlight,), "#3f6f9f"), ((QPalette.HighlightedText,), "#ffffff"),
                         ((QPalette.WindowText, QPalette.ButtonText, QPalette.Text), "#d6d6d6")):
        for role in roles:
            palette.setColor(role, QColor(color))
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor("#868686"))
    return palette


def draw(options):
    # The icons are in krita.dll, which Krita does not load without its window.
    ctypes.CDLL(os.path.join(QCoreApplication.applicationDirPath(), "krita.dll"))
    app = types.SimpleNamespace(
        icon=lambda name: QIcon(":/light_{}.svg".format(name)),  # light icons go with the dark theme
        readSetting=lambda _group, _name, default: default)  # not the user's settings
    docker.Krita = extension.Krita = types.SimpleNamespace(instance=lambda: app)
    QApplication.setStyle(QStyleFactory.create("Fusion"))
    QApplication.setPalette(dark_palette())
    QApplication.setFont(QFont("Segoe UI", 9))

    dock = docker.ObjectSelectDocker(run=None)
    if any(button.icon().pixmap(18).isNull() for button in (dock.select_button, dock.mask_button, dock.adjust_button)):
        raise ValueError("Krita's icons were not found")
    panel = dock.widget()
    panel.setParent(None)
    panel.setAttribute(Qt.WA_DontShowOnScreen, True)
    panel.show()
    height = panel.heightForWidth(WIDTH)
    panel.resize(WIDTH, height)

    size = QSize(WIDTH + 2 * MARGIN, TITLE_HEIGHT + height + 2 * MARGIN)
    image = QImage(size * SCALE, QImage.Format_ARGB32_Premultiplied)
    image.setDevicePixelRatio(SCALE)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#18171c"))
    painter.drawRoundedRect(QRectF(0, 0, size.width(), size.height()), 10, 10)
    bar = QRectF(MARGIN, MARGIN, WIDTH, TITLE_HEIGHT)
    painter.fillRect(bar, QColor("#222222"))
    font = QFont("Segoe UI")
    font.setPixelSize(12)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor("#d6d6d6"))
    painter.drawText(bar.adjusted(10, 0, 0, 0), Qt.AlignVCenter, dock.windowTitle())
    panel.render(painter, QPoint(MARGIN, MARGIN + TITLE_HEIGHT), flags=QWidget.DrawWindowBackground | QWidget.DrawChildren)
    painter.end()
    print(options["out"])
    return image.save(options["out"])
