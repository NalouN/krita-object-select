"""The panel and the shortcuts file. Run with: python tools/run_tests.py"""
import glob
import os
import types
import unittest
from unittest import mock
from xml.etree import ElementTree

from krita import Krita
from object_select import docker, extension
from PyQt5.QtCore import QCoreApplication, QEvent, QPoint
from PyQt5.QtGui import QColor, QHelpEvent, QKeySequence, QPalette
from PyQt5.QtWidgets import QAction, QApplication


class DockerTest(unittest.TestCase):
    def panel(self, run=lambda method, to_mask: None, actions=None, saved=None):
        """The panel, with settings kept in ``saved`` instead of the user's."""
        saved = {} if saved is None else saved
        app = types.SimpleNamespace(
            action=(actions or {}).get, icon=Krita.instance().icon,
            readSetting=lambda group, name, default: saved.get((group, name), default),
            writeSetting=lambda group, name, value: saved.update({(group, name): value}))
        krita = types.SimpleNamespace(instance=lambda: app)
        for module in (docker, extension):
            patch = mock.patch.object(module, "Krita", krita)
            patch.start()
            self.addCleanup(patch.stop)
        return docker.ObjectSelectDocker(run)

    def test_buttons_and_method(self):
        runs, saved = [], {}
        panel = self.panel(lambda *args: runs.append(args), saved=saved)
        panel.select_button.click()
        panel.mask_button.click()
        panel.method.buttons["grabcut"].click()
        panel.select_button.click()
        panel.mask_button.click()
        self.assertEqual(runs, [("ai", False), ("ai", True), ("grabcut", False), ("grabcut", True)])
        self.assertEqual(saved, {("object_select", "method"): "grabcut"})
        self.assertEqual(self.panel(saved=saved).method.value(), "grabcut")

    def test_status(self):
        messages = ["No object found.", "Install <it>: https://a.b/c.exe", None]
        panel = self.panel(lambda method, to_mask: messages.pop(0))
        hint = panel.status.text()
        panel.select_button.click()
        self.assertEqual(panel.status.text(), "No object found.")
        panel.select_button.click()
        self.assertIn('&lt;it&gt;: <a href="https://a.b/c.exe">', panel.status.text())
        self.assertTrue(panel.status.openExternalLinks())
        panel.select_button.click()
        self.assertIn("Done.", panel.status.text())
        panel.canvasChanged(None)
        self.assertEqual(panel.status.text(), hint)

    def test_layers(self):
        saved = {}
        choice = self.panel(saved=saved).layers
        self.assertEqual([choice.itemData(i) for i in range(choice.count())], ["all", "current", "below"])
        choice.setCurrentIndex(2)
        choice.activated.emit(2)
        self.assertEqual(saved, {("object_select", "layers"): "below"})

    def test_tooltips(self):
        def tooltip(button):
            QCoreApplication.sendEvent(button, QHelpEvent(QEvent.ToolTip, QPoint(), QPoint()))
            return button.toolTip()

        action = QAction()
        action.setShortcut(QKeySequence("Ctrl+Shift+O"))
        panel = self.panel(actions={"object_select_ai": action})
        self.assertIn("Fit the selection to the object. (", tooltip(panel.select_button))
        self.assertTrue(tooltip(panel.mask_button).endswith("selection."))  # Krita has no such action yet
        panel.method.buttons["grabcut"].click()  # the shortcut always uses the AI
        self.assertEqual(tooltip(panel.select_button), "Fit the selection to the object.")

    def test_update_button(self):
        panel = self.panel()
        self.assertTrue(panel.update_button.isHidden())
        panel._update_check.found.emit("9.9.9")
        self.assertFalse(panel.update_button.isHidden())
        self.assertIn("9.9.9", panel.update_button.toolTip())
        panel.widget().resize(200, 300)
        panel.widget().layout().activate()
        self.assertLessEqual(panel.update_button.geometry().right(), 200 - 8)  # inside the margin

        def exec_(box):
            self.assertIn("9.9.9", box.text())
            box.clickedButton = lambda: box.buttons()[choice]

        with mock.patch.object(docker.QMessageBox, "exec_", exec_), \
                mock.patch.object(docker.QApplication, "clipboard") as clipboard:
            choice = 0
            panel.update_button.click()
            clipboard.return_value.setText.assert_called_once_with(docker.ADDRESS)
            choice = 1
            panel.update_button.click()
            clipboard.return_value.setText.assert_called_once()

    def test_main_button_follows_the_theme(self):
        panel = self.panel()
        before = QApplication.palette()
        self.addCleanup(QApplication.setPalette, before)
        for color in ("#aa3300", "#0033aa"):
            palette = QPalette(before)
            palette.setColor(QPalette.Highlight, QColor(color))
            QApplication.setPalette(palette)
            panel.select_button.resize(200, 40)
            self.assertEqual(panel.select_button.grab().toImage().pixelColor(5, 20).name(), color)

    def test_icons_exist(self):
        # Krita only loads its icons with its window: check that its own menus use the same names.
        folder = os.path.join(QCoreApplication.applicationDirPath(), "..", "share", "krita", "actions")
        known = {icon.text for path in glob.glob(os.path.join(folder, "*.action"))
                 for icon in ElementTree.parse(path).iter("icon")}
        self.assertLessEqual({item.icon for item in extension.ACTIONS}, known)

    def test_shortcuts_file(self):
        plugins = os.path.dirname(os.path.dirname(docker.__file__))
        folders = (plugins, os.path.join(os.path.dirname(plugins), "actions"))  # repository, or installed
        path = next(p for p in (os.path.join(f, "object_select.action") for f in folders) if os.path.isfile(p))
        found = [(a.get("name"), a.findtext("icon"), a.findtext("toolTip"))
                 for a in ElementTree.parse(path).iter("Action")]
        self.assertEqual([f[:2] for f in found], [(item.name, item.icon) for item in extension.ACTIONS])
        self.assertEqual([f[2] for f in found], [item.tooltip for item in extension.ACTIONS])
