"""Every interface text has a French version, and none is left over. Run with: python tools/run_tests.py"""
import ast
import os
import re
import unittest

from object_select import texts

PLUGIN = os.path.dirname(texts.__file__)


def used_texts():
    for name in ("adjust.py", "extension.py", "docker.py"):
        with open(os.path.join(PLUGIN, name), encoding="utf-8") as f:
            for node in ast.walk(ast.parse(f.read())):
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "tr":
                    yield ast.literal_eval(node.args[0])


class TextsTest(unittest.TestCase):
    def test_translations(self):
        same_in_french = {"Object Select", "Object Select (GrabCut)", "GrabCut"}
        self.assertEqual(set(used_texts()) - same_in_french, set(texts.FRENCH))

    def test_as_html(self):
        self.assertEqual(texts.as_html("L'objet <a>\nhttps://a.b/c.exe\n\nEnd"),
                         "L'objet &lt;a&gt;<br><a href=\"https://a.b/c.exe\">https://a.b/c.exe</a><br><br>End")

    def test_placeholders(self):
        for english, french in texts.FRENCH.items():
            self.assertEqual(re.findall(r"{\w*}", english), re.findall(r"{\w*}", french), english)
