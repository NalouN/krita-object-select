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
from PyQt5.QtGui import QHelpEvent, QKeySequence
from PyQt5.QtWidgets import QAction


class DockerTest(unittest.TestCase):
    def test_buttons(self):
        actions = {item.name: QAction() for item in extension.ACTIONS}
        actions["object_select_ai"].setShortcut(QKeySequence("Ctrl+Shift+O"))
        clicked, saved = [], []
        for name, action in actions.items():
            action.triggered.connect(lambda _checked=False, name=name: clicked.append(name))
        krita = types.SimpleNamespace(
            instance=lambda: types.SimpleNamespace(
                action=actions.get, icon=Krita.instance().icon, writeSetting=lambda *args: saved.append(args)))
        with mock.patch.object(docker, "Krita", krita):
            panel = docker.ObjectSelectDocker()
            buttons = panel.findChildren(docker.ActionButton)
            for button in buttons:
                button.click()
            self.assertEqual(clicked, [item.name for item in extension.ACTIONS])
            buttons[0].event(QHelpEvent(QEvent.ToolTip, QPoint(), QPoint()))
            self.assertIn("Fit the selection to the object. (", buttons[0].toolTip())
            choice = panel.findChild(docker.LayersChoice)
            self.assertEqual([choice.itemData(i) for i in range(choice.count())], ["all", "current", "below"])
            choice.setCurrentIndex(2)
            choice.activated.emit(2)
            self.assertEqual(saved, [("object_select", "layers", "below")])
            if os.environ.get("OBJECT_SELECT_PANEL_IMAGE"):
                panel.resize(260, 90)
                panel.grab().save(os.environ["OBJECT_SELECT_PANEL_IMAGE"])

    def test_button_before_the_actions_exist(self):
        krita = types.SimpleNamespace(
            instance=lambda: types.SimpleNamespace(action=lambda name: None, icon=Krita.instance().icon))
        with mock.patch.object(docker, "Krita", krita):
            docker.ActionButton(extension.ACTIONS[0]).click()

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
