"""The check for a newer version, without the network. Run with: python tools/run_tests.py"""
import types
import unittest
from datetime import date
from unittest import mock

from object_select import updates


class UpdatesTest(unittest.TestCase):
    def setUp(self):
        self.saved, self.found, self.asked = {}, [], []
        app = types.SimpleNamespace(
            readSetting=lambda group, name, default: self.saved.get((group, name), default),
            writeSetting=lambda group, name, value: self.saved.update({(group, name): value}))
        for patch in (mock.patch.object(updates, "Krita", types.SimpleNamespace(instance=lambda: app)),
                      mock.patch.object(updates, "VERSION", "1.9.0"),
                      mock.patch.object(updates.UpdateCheck, "_ask", lambda _check: self.asked.append(True))):
            patch.start()
            self.addCleanup(patch.stop)
        self.check = updates.UpdateCheck()
        self.check.found.connect(self.found.append)

    def answer(self, data, error=0):
        self.check._finished(types.SimpleNamespace(
            error=lambda: error, readAll=lambda: data, deleteLater=lambda: None))

    def test_compares_numbers(self):
        self.assertTrue(updates.is_newer("1.10.0"))
        for version in ("1.9.0", "1.8.5", "", "2.0.0-beta", "latest"):
            self.assertFalse(updates.is_newer(version), version)

    def test_new_version(self):
        self.check.start()
        self.check.start()  # the panel is shown again
        self.assertEqual((self.asked, self.found), ([True], []))
        self.answer(b'{"tag_name": "v1.10.0"}')
        self.assertEqual(self.found, ["1.10.0"])
        self.assertEqual(self.saved[updates.LAST_CHECK_SETTING], date.today().isoformat())

    def test_same_day(self):
        self.saved = {updates.LAST_CHECK_SETTING: date.today().isoformat(), updates.LATEST_SETTING: "1.10.0"}
        self.check.start()
        self.assertEqual((self.asked, self.found), ([], ["1.10.0"]))

    def test_up_to_date(self):
        self.answer(b'{"tag_name": "v1.9.0"}')
        self.assertEqual(self.found, [])

    def test_problems_are_silent(self):
        for data in (b"", b"<html>", b"[]", b"{}", b'{"tag_name": null}', b'{"tag_name": "<b>9.9.9</b>"}'):
            self.answer(data)
        self.answer(b'{"tag_name": "v9.9.9"}', error=3)
        self.assertEqual((self.found, self.saved), ([], {}))
