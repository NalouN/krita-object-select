"""Checks Krita, the installed plugin, the developer setup and the log: python tools/doctor.py [--logs 30]"""
import argparse
import os
import re

import _common as c

OK, WARN, BAD = "[ OK ]", "[WARN]", "[FAIL]"


def check_krita(expected):
    print("== Krita")
    folder = c.find_krita_dir()
    if not folder:
        print(BAD, "Krita not found (set KRITA_DIR to the folder that contains krita.exe)")
        return
    version = c.krita_python(folder)
    print(OK if version == expected else BAD, "{} | Python {} (libraries built for {})".format(folder, version, expected))


def source_files():
    return sorted(n for n in os.listdir(c.PLUGIN) if os.path.isfile(os.path.join(c.PLUGIN, n)))


def read_text(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def check_folder(folder, vendor):
    """Libraries and models of a plugin folder."""
    libs = os.path.join(folder, "libs")
    for name in ("numpy", "cv2", "onnxruntime"):
        found = os.path.isfile(os.path.join(libs, name, "__init__.py"))
        print(OK if found else BAD, "libs/" + name)
    for entry in vendor["files"]:
        if entry["name"].endswith(".onnx"):
            path = os.path.join(folder, "models", entry["name"])
            state = "missing" if not os.path.isfile(path) else "" if c.sha256(path) == entry["sha256"] else "damaged"
            print(BAD if state else OK, "models/" + entry["name"], state)


def check_install(vendor):
    print("== Installed plugin")
    folder = os.path.join(c.PYKRITA, "object_select")
    if not os.path.isdir(folder):
        print(WARN, "Not installed (run Install.bat)")
        return
    if os.path.normcase(os.path.realpath(folder)) == os.path.normcase(os.path.realpath(c.PLUGIN)):
        print(OK, "Linked to this repository")
    elif not os.path.isfile(os.path.join(folder, "extension.py")):
        print(WARN, "Old version from before 1.0.0 (run Install.bat, it is kept aside):", folder)
    else:
        changed = [n for n in source_files() if not os.path.isfile(os.path.join(folder, n))
                   or read_text(os.path.join(folder, n)) != read_text(os.path.join(c.PLUGIN, n))]
        print(WARN if changed else OK, "Copy,", "different from this repository: " + ", ".join(changed) if changed
              else "same code as this repository")
    check_folder(folder, vendor)
    desktop = os.path.join(c.PYKRITA, "object_select.desktop")
    print(OK if os.path.isfile(desktop) else BAD, "object_select.desktop")
    settings = read_text(c.KRITARC).decode("utf-8", "replace") if os.path.isfile(c.KRITARC) else ""
    enabled = re.search(r"^enable_object_select=true", settings, re.M)
    print(OK if enabled else WARN, "Enabled in Krita" if enabled else "Not enabled: Python Plugin Manager > Object Select")


def check_dev(vendor):
    print("== Developer setup")
    if os.path.isdir(c.LIBS):
        check_folder(c.PLUGIN, vendor)
    else:
        print(WARN, "Run python tools/setup_dev.py to use run_tests.py and segment_image.py")


def check_log(count):
    print("== Krita log")
    if not os.path.isfile(c.KRITA_LOG):
        print("   No log:", c.KRITA_LOG)
        return
    lines = read_text(c.KRITA_LOG).decode("utf-8", "replace").splitlines()
    lines = [line for line in lines if re.search(r"object_select|Traceback|Error.*python", line, re.I)]
    print("   {} relevant line(s) in {}".format(len(lines), c.KRITA_LOG))
    for line in lines[-count:]:
        print("   ", line)


def main():
    c.utf8_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=int, default=10, help="number of log lines to show")
    args = parser.parse_args()
    vendor = c.load_vendor()
    check_krita(vendor["python"])
    check_install(vendor)
    check_dev(vendor)
    check_log(max(1, args.logs))


if __name__ == "__main__":
    main()
