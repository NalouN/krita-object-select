"""Asks GitHub for the number of the latest version, at most once a day. Only that question is sent."""
import json
import re
from datetime import date

from krita import Krita
from PyQt5.QtCore import QObject, QUrl, pyqtSignal

VERSION = "1.3.2"  # checked by tools/make_release.py
ADDRESS = "https://github.com/NalouN/krita-object-select"  # what users paste in Krita to install
RELEASE_PAGE = ADDRESS + "/releases/latest"
API_URL = "https://api.github.com/repos/NalouN/krita-object-select/releases/latest"
TIMEOUT = 10000  # milliseconds
LAST_CHECK_SETTING = ("object_select", "last_update_check")
LATEST_SETTING = ("object_select", "latest_version")


def _numbers(version):
    """"v1.10.0" -> (1, 10, 0). None if it is not a version number."""
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", version)
    return tuple(int(part) for part in match.groups()) if match else None


def is_newer(version):
    numbers = _numbers(version)
    return numbers is not None and numbers > _numbers(VERSION)


def read_answer(data):
    """Version number in GitHub's answer, or "" if it is not the expected one."""
    try:
        tag = json.loads(data)["tag_name"]
        return tag.lstrip("v") if _numbers(tag) else ""
    except (ValueError, KeyError, TypeError):
        return ""


class UpdateCheck(QObject):
    """Emits ``found`` with the number of a newer version. Stays silent on any problem, such as no connection."""

    found = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._started = False
        self._network = None

    def start(self):
        if self._started:  # once per Krita session
            return
        self._started = True
        self._announce()  # what the last check found
        if Krita.instance().readSetting(*LAST_CHECK_SETTING, "") != date.today().isoformat():
            self._ask()

    def _announce(self):
        latest = Krita.instance().readSetting(*LATEST_SETTING, "")
        if is_newer(latest):
            self.found.emit(latest)

    def _ask(self):
        from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkRequest

        request = QNetworkRequest(QUrl(API_URL))
        request.setTransferTimeout(TIMEOUT)
        self._network = QNetworkAccessManager(self)
        self._network.finished.connect(self._finished)
        self._network.get(request)  # does not wait for the answer

    def _finished(self, reply):
        latest = read_answer(bytes(reply.readAll())) if not reply.error() else ""
        reply.deleteLater()
        if latest:
            Krita.instance().writeSetting(*LAST_CHECK_SETTING, date.today().isoformat())
            Krita.instance().writeSetting(*LATEST_SETTING, latest)
            self._announce()
