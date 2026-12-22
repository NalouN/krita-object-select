"""Panel with one button per action. The actions themselves are in extension.py."""
from krita import DockWidget, Krita
from PyQt5.QtCore import QEvent, QSize, Qt
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QComboBox, QHBoxLayout, QSizePolicy, QToolButton, QVBoxLayout, QWidget

from .extension import ACTIONS, ALL_LAYERS, CURRENT_AND_BELOW, CURRENT_LAYER, SETTINGS, layers_setting
from .texts import tr


class ActionButton(QToolButton):
    def __init__(self, action):
        super().__init__()
        self._action = action
        self.setText(action.label)
        self.setIconSize(QSize(22, 22))
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAutoRaise(True)
        self.setFocusPolicy(Qt.NoFocus)  # the canvas keeps the keyboard
        self.clicked.connect(self._trigger)
        self._update_icon()

    def _krita_action(self):
        # Looked up each time: Krita creates its panels before the actions of the window.
        return Krita.instance().action(self._action.name)

    def _trigger(self):
        action = self._krita_action()
        if action is not None:
            action.trigger()

    def _update_icon(self):
        self.setIcon(Krita.instance().icon(self._action.icon))

    def event(self, event):
        if event.type() == QEvent.ToolTip:  # the user can change the shortcut at any time
            action = self._krita_action()
            shortcut = action.shortcut().toString(QKeySequence.NativeText) if action is not None else ""
            self.setToolTip(self._action.tooltip + (" ({})".format(shortcut) if shortcut else ""))
        return super().event(event)

    def changeEvent(self, event):
        if event.type() == QEvent.PaletteChange:  # light or dark theme
            self._update_icon()
        super().changeEvent(event)


class LayersChoice(QComboBox):
    def __init__(self):
        super().__init__()
        self.setToolTip(tr("Layers used to find the object."))
        self.setFocusPolicy(Qt.NoFocus)
        for text, value in ((tr("All layers"), ALL_LAYERS), (tr("Current layer"), CURRENT_LAYER),
                            (tr("Current layer and below"), CURRENT_AND_BELOW)):
            self.addItem(text, value)
        self.setCurrentIndex(self.findData(layers_setting()))
        self.activated.connect(self._save)

    def _save(self):
        Krita.instance().writeSetting(*SETTINGS, self.currentData())

    def showEvent(self, event):  # it may have been changed in another window
        self.setCurrentIndex(self.findData(layers_setting()))
        super().showEvent(event)


class ObjectSelectDocker(DockWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("Object Select"))
        panel = QWidget(self)
        rows = QVBoxLayout(panel)
        rows.setContentsMargins(2, 2, 2, 2)
        buttons = QHBoxLayout()
        buttons.setSpacing(2)
        for action in ACTIONS:
            buttons.addWidget(ActionButton(action))
        rows.addLayout(buttons)
        rows.addWidget(LayersChoice())
        rows.addStretch()
        self.setWidget(panel)

    def canvasChanged(self, canvas):
        pass
