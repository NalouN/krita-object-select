"""Builds the zip for GitHub Releases: python tools/make_release.py 1.0.0

The zip can be imported by Krita or installed with Install.bat. It contains the libraries and the AI models, so both work
offline. Install.bat, Uninstall.bat and the docs are at the root, the rest is in files/.
"""
import os
import sys
import zipfile

import _common as c

ROOT_ITEMS = ["Install.bat", "Uninstall.bat", "README.md", "README.fr.md", "LICENSE", "THIRD_PARTY.md", "CHANGELOG.md",
              "CONTRIBUTING.md", "docs"]
FILES_ITEMS = ["install.ps1", "vendor.json", "krita_plugin"]
SKIP_DIRS = {"__pycache__", "libs", "models"}  # libs and models: a developer install


def iter_files(items):
    for item in items:
        path = os.path.join(c.ROOT, item)
        if os.path.isfile(path):
            yield path
        elif not os.path.isdir(path):
            raise SystemExit("Missing: " + item)
        for folder, dirs, names in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for name in sorted(names):
                yield os.path.join(folder, name)


def main():
    c.utf8_console()
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    version = sys.argv[1]
    with open(os.path.join(c.ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        if "## " + version not in f.read():
            raise SystemExit("Add a section for {} to CHANGELOG.md first.".format(version))
    with open(os.path.join(c.PLUGIN, "updates.py"), encoding="utf-8") as f:
        if 'VERSION = "{}"'.format(version) not in f.read():
            raise SystemExit("Set VERSION to {} in updates.py first.".format(version))
    vendor = [c.vendor_file(entry) for entry in c.load_vendor()["files"]]

    top = "krita-object-select-" + version
    out = os.path.join(c.ROOT, "dist", "krita-object-select.zip")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for prefix, items in (("", ROOT_ITEMS), ("files/", FILES_ITEMS)):
            for path in iter_files(items):
                z.write(path, "{}/{}{}".format(top, prefix, os.path.relpath(path, c.ROOT).replace("\\", "/")))
        plugin = top + "/files/krita_plugin/object_select/"
        z.writestr(plugin, "")  # Krita's importer looks for this folder entry
        z.writestr(plugin + ".installed_by_object_select", "")  # lets install.ps1 replace or remove it
        for path in vendor:
            if path.endswith(".whl"):
                with zipfile.ZipFile(path) as wheel:
                    for name in c.wheel_files(wheel):
                        z.writestr(plugin + "libs/" + name, wheel.read(name))
            else:
                z.write(path, plugin + "models/" + os.path.basename(path))
    print("{} ({:.0f} MB)".format(out, os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()
