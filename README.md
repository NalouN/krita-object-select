# Object Select for Krita

**English** · [Français](README.fr.md)

![Draw a rough selection, run Object Select, then mask or cut out the object](docs/images/steps.png)

**[⬇ Download for Windows](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)** · [Install](#install) · [How to use it](#how-to-use-it) ·
[If something goes wrong](#if-something-goes-wrong)

**Draw a rough selection around an object, and get a clean one.**

Object Select is a free, open-source Krita plugin, similar to Photoshop's object selection tool. The result is a normal
Krita selection: use it to make a mask, cut out the object, or paint inside it.

- **Two methods.** A small AI model that recognises objects, and GrabCut, which separates them by colour.
- **Runs on your computer.** No account, nothing sent online, no graphics card needed.
- **Works on what you see.** The object can be spread over several layers.

## Install

You need Windows 10/11 and Krita **5.3** (tested with 5.3.1).

1. **[Download krita-object-select.zip](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)**
   (about 115 MB, the AI model is included) and extract it (right-click > *Extract All*).
2. Close Krita.
3. Double-click **`Install.bat`**.

You can delete the extracted folder afterwards.

- **Windows shows a blue warning?** The file is not signed. Click *More info > Run anyway*. The script is readable:
  [install.ps1](install.ps1).
- **Update:** download the latest version and run `Install.bat` again.
- **Uninstall:** double-click `Uninstall.bat`.

## How to use it

1. Draw a selection around the object, with the rectangle or the lasso. It should contain the whole object.
2. Run **Tools > Scripts > Object Select (AI)**.
3. The selection now fits the object.

**To make a mask:** right-click the layer, then *Add > Add Transparency Mask*. Krita builds it from the selection.

**To go faster:** give it a shortcut in *Settings > Configure Krita > Keyboard Shortcuts* (search for "Object Select").

### Which version should I use?

| | Best for | How it uses your selection |
|---|---|---|
| **AI** | Most cases, busy backgrounds | Only the rectangle around it, so a quick shape is enough |
| **GrabCut** | Objects whose colours differ from the background | Never selects anything outside it, so a lasso close to the object helps |

If one gives a poor result, undo and try the other.

## Current limits

- One object at a time.
- Fine details such as hair or fur are not cut out strand by strand.
- Windows only.

## If something goes wrong

| Message | What to do |
|---|---|
| *First draw a selection...* | Draw a selection on the canvas before running the plugin. |
| *No object found...* | Draw the selection closer to the object, or try the other version. |
| *GrabCut needs some background...* | The selection covers the whole image. Make it smaller, or use the AI version. |
| *A library is missing...* or *The AI model is missing...* | Close Krita and run `Install.bat` again. |
| *This version of Krita is not supported...* (installer) | Install Krita 5.3. |
| The menu entries are missing | Tick *Object Select* in *Settings > Configure Krita > Python Plugin Manager*, then restart Krita. |

For anything else, open an [issue](https://github.com/NalouN/krita-object-select/issues) in English or French.

## For developers

- `krita_plugin/object_select/extension.py`: menu actions, reading and writing in Krita.
- `krita_plugin/object_select/segmentation.py`: both methods, without any Krita code.
- `vendor.json`: libraries and models, with their address and checksum.
- In a git clone, `Install.bat` links the plugin folder instead of copying it, and downloads the dependencies.
- Tests, with Python 3.13 and the plugin installed: `python -m unittest discover -s tests -v`
- Release zip: `python tools/make_release.py 1.0.0`

## Related projects

- [Krita Bridge](https://github.com/NalouN/painter-krita-bridge): paint over Substance 3D Painter textures in Krita, by the
  same author.

## Author

Made by **Jeremy Roman**, 3D artist at **Nosense Studio**: [naloun.com](https://www.naloun.com/) ·
[Gumroad](https://naloun.gumroad.com/)

## License

[MIT](LICENSE) © Jeremy Roman. Free, including for commercial work. The AI model and the libraries have their own
licenses: see [THIRD_PARTY.md](THIRD_PARTY.md).

Independent, unofficial project, not affiliated with the Krita Foundation. Krita is a trademark of the Stichting Krita
Foundation.
