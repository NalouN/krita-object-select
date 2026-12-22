"""Puts the release zip in the local branch "master", for Krita's "Import Python Plugin from Web".

    python tools/make_release.py <version>
    python tools/make_install_branch.py

Given the address of a GitHub project, Krita downloads its branch "master" (the code is in "main"). This branch has a single
commit, replaced each time, so old versions do not pile up. It is not published: see the release steps in CLAUDE.md.
"""
import os
import subprocess
import sys
import zipfile

import _common as c

BRANCH = "refs/heads/master"
MAX_SIZE = 100 * 1024 * 1024  # GitHub refuses larger files


def git(*args):
    return subprocess.run(("git",) + args, cwd=c.ROOT, stdout=subprocess.PIPE).stdout.decode("utf-8").strip()


def main():
    c.utf8_console()
    path = os.path.join(c.ROOT, "dist", "krita-object-select.zip")
    if not os.path.isfile(path):
        raise SystemExit("Run make_release.py first.")
    if git("symbolic-ref", "HEAD") == BRANCH:
        raise SystemExit("Go back to the branch main first.")
    with zipfile.ZipFile(path) as z:
        files = [item for item in z.infolist() if not item.is_dir()]
        too_large = [item.filename for item in files if item.file_size >= MAX_SIZE]
        if too_large:
            raise SystemExit("Too large for GitHub: " + ", ".join(too_large))
        message = files[0].filename.split("/")[0] + ", ready to import in Krita\n"
        # fast-import stores the files as they are, without touching the working folder.
        process = subprocess.Popen(["git", "fast-import", "--quiet", "--force"], cwd=c.ROOT, stdin=subprocess.PIPE)
        write = process.stdin.write
        write("commit {}\ncommitter {}\n".format(BRANCH, git("var", "GIT_COMMITTER_IDENT")).encode("utf-8"))
        write("data {}\n{}\ndeleteall\n".format(len(message), message).encode("ascii"))
        for item in files:
            data = z.read(item)
            name = item.filename.split("/", 1)[1]  # GitHub adds its own top folder
            write("M 100644 inline {}\ndata {}\n".format(name, len(data)).encode("utf-8"))
            write(data + b"\n")
        write(b"done\n")
        process.stdin.close()
    if process.wait():
        raise SystemExit("git fast-import failed.")
    print("Branch master:", git("log", "-1", "--format=%h %s", BRANCH))


if __name__ == "__main__":
    sys.exit(main())
