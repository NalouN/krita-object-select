"""Panel: three buttons, how to find the object, and a line that says what happened. The work is in extension.py
and adjust.py."""
from krita import DockWidget, Krita
from PyQt5.QtCore import QEvent, QSize, Qt
from PyQt5.QtGui import QIcon, QKeySequence, QPainter, QPalette
from PyQt5.QtWidgets import (QApplication, QButtonGroup, QComboBox, QFormLayout, QHBoxLayout, QLabel, QMessageBox,
                             QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from .adjust import adjust_selection
from .extension import (ACTIONS, AI, ALL_LAYERS, COLOURS, CURRENT_AND_BELOW, CURRENT_LAYER, LAYERS_SETTING,
                        METHOD_SETTING, layers_setting, method_setting)
from .texts import as_html, tr
from .updates import ADDRESS, RELEASE_PAGE, VERSION, UpdateCheck

ICON_SIZE = QSize(18, 18)
MAIN_STYLE = """
QPushButton {{ background: {back}; color: {text}; font-weight: bold;
              border: 1px solid {back}; border-radius: 4px; padding: 8px; }}
QPushButton:hover {{ border-color: {text}; }}
QPushButton:pressed {{ background: {pressed}; }}
"""
CHOICE_STYLE = """
QPushButton {{ background: transparent; border: 1px solid {border}; border-radius: 4px; padding: 4px; }}
QPushButton:hover {{ border-color: {back}; }}
QPushButton:checked {{ background: {tint}; border-color: {back}; }}
"""
UPDATE_STYLE = """
QPushButton { background: #e8a33d; color: #2b1c00; font-weight: bold; border: none; border-radius: 10px; padding: 0; }
QPushButton:hover { background: #f5b95c; }
"""


def _find_action(method, to_mask):
    """The menu action that does the same as a button, or None (there is no mask by colour in the menu)."""
    return next((item for item in ACTIONS if (item.method, item.to_mask) == (method, to_mask)), None)


class PanelButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setFocusPolicy(Qt.NoFocus)  # the canvas keeps the keyboard
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)  # the panel can be narrow


class RunButton(PanelButton):
    def __init__(self, text, icon):
        super().__init__(text)
        self._icon = icon
        self.setIconSize(ICON_SIZE)
        self._update_icon()

    def _update_icon(self):
        self.setIcon(Krita.instance().icon(self._icon))

    def changeEvent(self, event):
        if event.type() == QEvent.PaletteChange:  # light or dark theme
            self._update_icon()
        super().changeEvent(event)


class ThemedButton(PanelButton):
    """With a style sheet in the colours of Krita's theme."""

    STYLE = CHOICE_STYLE

    def __init__(self, text):
        super().__init__(text)
        self._update_colors()
        # A widget with a style sheet does not follow the theme by itself.
        QApplication.instance().paletteChanged.connect(self._update_colors)

    def _update_colors(self, _palette=None):
        palette = QApplication.palette()
        back, window = palette.color(QPalette.Highlight), palette.color(QPalette.Window)
        self.setStyleSheet(self.STYLE.format(
            back=back.name(), text=palette.color(QPalette.HighlightedText).name(), pressed=back.darker(120).name(),
            tint=_mix(window, back, 0.4), border=_mix(window, palette.color(QPalette.WindowText), 0.25)))


def _mix(first, second, amount):
    """Colour between two others, for a style sheet."""
    return "rgb({}, {}, {})".format(*(round(a + (b - a) * amount)
                                      for a, b in zip(first.getRgb()[:3], second.getRgb()[:3])))


class MainButton(ThemedButton):
    STYLE = MAIN_STYLE

    def __init__(self, text, icon):
        self._icon = icon
        super().__init__(" " + text)  # style sheets leave no space after the icon
        self.setIconSize(ICON_SIZE)

    def _update_colors(self, _palette=None):
        super()._update_colors()
        pixmap = Krita.instance().icon(self._icon).pixmap(ICON_SIZE)
        if not pixmap.isNull():  # Krita's icon is made for the panel's background: give it the colour of the text
            painter = QPainter(pixmap)
            painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
            painter.fillRect(pixmap.rect(), QApplication.palette().highlightedText())
            painter.end()
        self.setIcon(QIcon(pixmap))


class MethodChoice(QWidget):
    def __init__(self):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        group = QButtonGroup(self)  # only one stays pressed
        self.buttons = {}
        for value, text, tooltip in (
                (AI, tr("AI"), tr("Recognises objects. Best in most cases.")),
                (COLOURS, tr("Colours"), tr("Separates the object by its colours (GrabCut). "
                                            "Best when they differ from the background."))):
            button = ThemedButton(text)
            button.setCheckable(True)
            button.setToolTip(tooltip)
            button.clicked.connect(
                lambda _checked=False, value=value: Krita.instance().writeSetting(*METHOD_SETTING, value))
            group.addButton(button)
            row.addWidget(button)
            self.buttons[value] = button
        self._load()

    def value(self):
        return COLOURS if self.buttons[COLOURS].isChecked() else AI

    def _load(self):
        self.buttons[method_setting()].setChecked(True)

    def showEvent(self, event):  # it may have been changed in another window
        self._load()
        super().showEvent(event)


class UpdateButton(PanelButton):
    """Small (!), only visible when a newer version exists."""

    def __init__(self):
        super().__init__("!")
        self._version = ""
        self.setStyleSheet(UPDATE_STYLE)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setFixedSize(20, 20)
        self.hide()
        self.clicked.connect(self._explain)

    def announce(self, version):
        self._version = version
        self.setToolTip(tr("Version {} is available. Click to see how to update.").format(version))
        self.show()

    def _explain(self):
        box = QMessageBox(self.window())
        box.setWindowTitle("Object Select")
        box.setTextFormat(Qt.RichText)
        box.setText(tr("<p><b>Object Select {version} is available.</b> <a href='{page}'>What's new</a></p>"
                       "<ol><li>Copy the address with the button below.</li>"
                       "<li>Save your work and restart Krita.</li>"
                       "<li>Open <b>Tools &gt; Scripts &gt; Import Python Plugin from Web...</b>, paste the address and "
                       "answer <b>Yes</b> to the questions.</li>"
                       "<li>Restart Krita again.</li></ol>").format(version=self._version, page=RELEASE_PAGE))
        copy = box.addButton(tr("Copy the address"), QMessageBox.AcceptRole)
        box.addButton(tr("Later"), QMessageBox.RejectRole)
        box.exec_()
        if box.clickedButton() is copy:
            QApplication.clipboard().setText(ADDRESS)


class LayersChoice(QComboBox):
    def __init__(self):
        super().__init__()
        self.setToolTip(tr("Layers used to find the object."))
        self.setFocusPolicy(Qt.NoFocus)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        for text, value in ((tr("All layers"), ALL_LAYERS), (tr("Current layer"), CURRENT_LAYER),
                            (tr("Current layer and below"), CURRENT_AND_BELOW)):
            self.addItem(text, value)
        self.setCurrentIndex(self.findData(layers_setting()))
        self.activated.connect(self._save)

    def _save(self):
        Krita.instance().writeSetting(*LAYERS_SETTING, self.currentData())

    def showEvent(self, event):  # it may have been changed in another window
        self.setCurrentIndex(self.findData(layers_setting()))
        super().showEvent(event)


class ObjectSelectDocker(DockWidget):
    """``run(method, to_mask)`` does the work and returns the message to show if it could not."""

    def __init__(self, run):
        super().__init__()
        self._run_method = run
        self.setWindowTitle(tr("Object Select"))
        panel = QWidget(self)
        rows = QVBoxLayout(panel)
        rows.setContentsMargins(8, 8, 8, 8)
        rows.setSpacing(6)

        self.select_button = MainButton(tr("Select the object"), _find_action(AI, False).icon)
        self.mask_button = RunButton(tr("Create a mask"), _find_action(AI, True).icon)
        for button, to_mask in ((self.select_button, False), (self.mask_button, True)):
            button.clicked.connect(lambda _checked=False, to_mask=to_mask: self._run(to_mask))
            button.installEventFilter(self)
            rows.addWidget(button)
        self.adjust_button = RunButton(tr("Adjust the selection..."), "selectionMask")
        self.adjust_button.setToolTip(tr("Grow, shrink, smooth or feather the selection, with a preview."))
        self.adjust_button.clicked.connect(self._adjust)
        rows.addWidget(self.adjust_button)

        self.method = MethodChoice()
        self.layers = LayersChoice()
        form = QFormLayout()
        form.setContentsMargins(0, 6, 0, 0)
        form.setSpacing(6)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.addRow(tr("Method"), self.method)
        form.addRow(tr("Layers"), self.layers)
        rows.addLayout(form)

        self.status = QLabel()
        self.status.setTextFormat(Qt.RichText)  # always through as_html
        self.status.setOpenExternalLinks(True)
        self.status.setWordWrap(True)
        policy = self.status.sizePolicy()
        policy.setHorizontalPolicy(QSizePolicy.Ignored)  # a long path in a message must not widen the panel
        self.status.setSizePolicy(policy)
        self.update_button = UpdateButton()
        bottom = QHBoxLayout()
        bottom.addWidget(self.status, 1)
        bottom.addWidget(self.update_button, 0, Qt.AlignTop)
        rows.addLayout(bottom)
        rows.addStretch()
        self.version = QLabel("v" + VERSION)
        self.version.setEnabled(False)  # greyed out, in the colours of the theme
        rows.addWidget(self.version, 0, Qt.AlignRight)
        self.setWidget(panel)
        self._show_hint()
        self._update_check = UpdateCheck(self)
        self._update_check.found.connect(self.update_button.announce)

    def showEvent(self, event):  # a hidden panel asks nothing
        self._update_check.start()
        super().showEvent(event)

    def _show(self, message):
        self.status.setText(as_html(message))

    def _show_hint(self):
        self._show(tr("Draw a rough selection around an object, then click a button."))

    def _run(self, to_mask):
        self._show(tr("Looking for the object..."))
        self.status.repaint()  # now: Krita is busy until the end
        message = self._run_method(self.method.value(), to_mask)
        self._show(message or tr("Done. If the result is not right, undo and try the other method."))

    def _adjust(self):
        message = adjust_selection(self.window())
        if message:
            self._show(message)

    def _tooltip(self, to_mask):
        text = _find_action(AI, to_mask).tooltip  # the same for both methods
        item = _find_action(self.method.value(), to_mask)
        if item is not None:
            # Looked up each time: Krita creates its panels before the actions, and the user can change the shortcut.
            action = Krita.instance().action(item.name)
            shortcut = action.shortcut().toString(QKeySequence.NativeText) if action is not None else ""
            if shortcut:
                return "{} ({})".format(text, shortcut)
        return text

    def eventFilter(self, watched, event):
        if event.type() == QEvent.ToolTip:
            watched.setToolTip(self._tooltip(watched is self.mask_button))
        return super().eventFilter(watched, event)

    def canvasChanged(self, canvas):  # another image: the last message is about the previous one
        self._show_hint()
