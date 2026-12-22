"""Prepares the repository for development: python tools/setup_dev.py

Puts the libraries and AI models of vendor.json into krita_plugin/object_select (ignored by Git), so the other tools
work. Does not change the plugin installed in Krita: for that, run Install.bat.
"""
import os
import shutil
import zipfile

import _common as c


def main():
    c.utf8_console()
    files = [c.vendor_file(entry) for entry in c.load_vendor()["files"]]
    for folder in (c.LIBS, c.MODELS):
        if os.path.isdir(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)
    for path in files:
        if path.endswith(".whl"):
            with zipfile.ZipFile(path) as wheel:
                wheel.extractall(c.LIBS, c.wheel_files(wheel))
        else:
            shutil.copy(path, c.MODELS)
    print("Ready. Next: python tools/run_tests.py")


if __name__ == "__main__":
    main()
