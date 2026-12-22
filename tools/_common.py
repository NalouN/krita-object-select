"""Paths and helpers shared by the developer tools (any Python 3.8+, no extra package)."""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "krita_plugin", "object_select")
LIBS = os.path.join(PLUGIN, "libs")
MODELS = os.path.join(PLUGIN, "models")

PYKRITA = os.path.expandvars(r"%APPDATA%\krita\pykrita")
KRITARC = os.path.expandvars(r"%LOCALAPPDATA%\kritarc")
KRITA_LOG = os.path.expandvars(r"%LOCALAPPDATA%\krita.log")


def utf8_console():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")


def load_vendor():
    with open(os.path.join(ROOT, "vendor.json"), encoding="utf-8") as f:
        return json.load(f)


def vendor_file(entry):
    """Path of a dependency, downloaded once into vendor/ and checked every time."""
    path = os.path.join(ROOT, "vendor", entry["name"])
    if not os.path.isfile(path):
        print("Downloading", entry["name"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(entry["url"], path + ".part")
        os.replace(path + ".part", path)
    if sha256(path) != entry["sha256"]:
        raise SystemExit("Wrong checksum, delete this file: " + path)
    return path


def wheel_files(wheel):
    """Names of the files the plugin needs in an open wheel (a zip). Leaves out what it never loads."""
    for name in wheel.namelist():
        parts = name.split("/")
        if (name.endswith(("/", ".pyi", ".pyc")) or "tests" in parts
                or parts[-1].startswith("opencv_videoio_ffmpeg")  # reading videos
                or (parts[0] == "onnxruntime" and parts[1] in ("tools", "transformers", "quantization"))):
            continue
        yield name


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def find_krita_dir():
    """Folder of krita.exe. Set KRITA_DIR if it is not in the usual place."""
    folders = [os.environ.get("KRITA_DIR", ""), os.path.expandvars(r"%ProgramFiles%\Krita (x64)\bin"),
               os.path.expandvars(r"%LOCALAPPDATA%\Programs\Krita (x64)\bin")]
    return next((f for f in folders if f and os.path.isfile(os.path.join(f, "krita.exe"))), None)


def krita_python(krita_dir):
    """Python version of Krita, written like in wheel names: cp313."""
    for path in glob.glob(os.path.join(krita_dir, "python3*.dll")):
        match = re.fullmatch(r"python(3\d+)\.dll", os.path.basename(path), re.I)
        if match:
            return "cp" + match.group(1)
    return None


def run_in_krita(task, timeout=120, **options):
    """Runs a task of ``krita_entry.py`` inside Krita, without a window. Returns True if it succeeded."""
    krita_dir = find_krita_dir()
    if not krita_dir:
        raise SystemExit("Krita not found. Set KRITA_DIR to the folder that contains krita.exe.")
    if not options.get("zip") and not (os.path.isdir(os.path.join(LIBS, "cv2")) and os.path.isdir(MODELS)):
        raise SystemExit("Libraries missing. Run first: python tools/setup_dev.py")

    with tempfile.TemporaryDirectory() as folder:
        output = os.path.join(folder, "output.txt")
        entry_dir = os.path.join(ROOT, "tools", "krita_side")
        env = dict(os.environ, PYTHONPATH=entry_dir, PYTHONDONTWRITEBYTECODE="1",
                   OBJECT_SELECT_LANG=options.get("lang", "en"),
                   OBJECT_SELECT_TASK=json.dumps(dict(options, task=task, output=output, folder=folder)))
        try:
            process = subprocess.run([os.path.join(krita_dir, "kritarunner.com"), "-s", "krita_entry"], cwd=entry_dir,
                                     env=env, timeout=timeout, stdin=subprocess.DEVNULL,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            console = process.stdout.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            console = "Krita did not finish within {} s.".format(timeout)
        text = ""
        if os.path.isfile(output):
            with open(output, encoding="utf-8") as f:
                text = f.read()
    # The last line tells whether the task went to its end: Krita's exit code does not.
    body, _, status = text.rstrip().rpartition("\n")
    if status not in ("SUCCESS", "FAILURE"):
        print(text, console, "Krita stopped before the end.", sep="\n")
        return False
    print(body)
    return status == "SUCCESS"
