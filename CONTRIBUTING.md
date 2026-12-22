# Contributing

Bug reports, tests on other versions of Krita, fixes and ideas are welcome, in English or French.

## Reporting a bug

If you can, include:
- your Krita and Windows versions;
- the image and the rough selection you used, if the result is bad and you can share them;
- the output of `python tools/doctor.py` (check it for private file paths first).

## Setting up

You need Krita 5.3 and any Python 3.8 or later.

```powershell
git clone --single-branch https://github.com/NalouN/krita-object-select
cd krita-object-select
python tools/setup_dev.py
python tools/run_tests.py
```

The code is in the branch `main`. The branch `master` only holds the built plugin (about 90 MB), because that is where Krita
looks when it imports a plugin from a GitHub address. `--single-branch` leaves it out.

To use your working copy in Krita, close it and run `.\Install.bat`: in a git clone, it links the plugin folder instead of
copying it. Restart Krita after each change.

## Developer tools

```powershell
python tools/setup_dev.py                 # libraries and AI models, once
python tools/run_tests.py                 # tests, inside Krita but without its window
python tools/segment_image.py photo.png --box 120 80 640 700   # preview of both methods
python tools/doctor.py                    # Krita, installed plugin, dependencies, log
python tools/render_panel.py              # redraws the panel image of the READMEs
python tools/make_release.py 1.1.0        # zip in dist/
python tools/run_tests.py --zip dist/krita-object-select.zip   # same tests on the zip
python tools/make_install_branch.py       # puts the zip in the local branch master
```

If Krita is not in its usual folder, set `KRITA_DIR` to the folder that contains `krita.exe`.

## Code rules

- `segmentation.py` holds the image processing and never imports Qt or Krita. `extension.py` is the Krita side (PyQt5).
- Interface text: write `tr("English text")` and add the French version to `texts.py`. `OBJECT_SELECT_LANG=en` or `fr`
  forces a language.
- Expected problems raise `UserError`, with a message an artist can understand. The user's selection stays unchanged.
- Do not rename the actions: keyboard shortcuts depend on their names.
- `README.md` and `README.fr.md` say the same thing: update both.

Before a pull request, run the tests and add a line to `CHANGELOG.md`, in an "Unreleased" section. By contributing, you
agree that your code is released under the MIT license.
