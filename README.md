# Object Select for Krita

**English** · [Français](README.fr.md)

![Draw a rough selection, run Object Select, then mask or cut out the object](docs/images/demo.gif)

**[⬇ Download for Windows](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip)** · [Install](#install) · [How to use it](#how-to-use-it) ·
[If something goes wrong](#if-something-goes-wrong)

**Draw a rough selection around an object, and get a clean one.**

Object Select is a free, open-source Krita plugin, similar to Photoshop's object selection tool. Get a normal Krita
selection, or mask the layer directly.

- **One click or one shortcut.** A small panel, or Ctrl+Shift+O for a clean selection and Ctrl+Shift+M for a mask.
- **Two methods.** A small AI model that recognises objects, and one that separates them by colour.
- **Adjustable edges.** Grow, shrink, smooth or feather any selection, with a preview.
- **Runs on your computer.** Your images never leave it. No account, no graphics card needed.
- **Works on the layers you choose.** The whole image, the current layer, or the current layer and those below.

> **You also use Substance 3D Painter?** Try [Krita Bridge](https://github.com/NalouN/painter-krita-bridge), by the same author: paint your
> textures in Krita, and get them back in Painter with Ctrl+S.

## Install

You need Windows 10/11 and Krita **5.3** (tested with 5.3.1). Krita 6 is not supported yet.

1. In Krita: **Tools > Scripts > Import Python Plugin from Web...**
2. Paste this address, then click **OK**:

   ```
   https://github.com/NalouN/krita-object-select
   ```

   Krita does not respond while it downloads the plugin (about 91 MB, the AI model is included). Wait for its next question.
3. Answer **Yes** to enable the plugin, then restart Krita.

- **With a file instead:** [download the zip](https://github.com/NalouN/krita-object-select/releases/latest/download/krita-object-select.zip),
  do not extract it, and choose it in **Tools > Scripts > Import Python Plugin from File...**
- **Update:** a small **(!)** appears in the panel when a new version is out: click it. To update, restart Krita, then import
  again before using the plugin. To know this, the panel asks GitHub for the latest version number, at most once a day.
- **Uninstall:** download and extract the zip, close Krita and double-click `Uninstall.bat`. To only turn it off, untick *Object Select*
  in *Settings > Configure Krita > Python Plugin Manager*.
- **The import does not work?** Download and extract the zip, close Krita and double-click `Install.bat`. If Windows shows a blue
  warning, the file is just not signed: click *More info > Run anyway*. The script is readable: [install.ps1](install.ps1).

## How to use it

1. Draw a selection around the object, with the rectangle or the lasso. It should contain the whole object.
2. Click a button in the **Object Select** panel, or press a shortcut:

<img src="docs/images/panel.png" width="348" alt="The Object Select panel in Krita: Select the object, Create a mask and Adjust the selection buttons, choice of method, and list of layers to use">

| Button | Shortcut | Result |
|---|---|---|
| **Select the object** | Ctrl+Shift+O | The selection fits the object |
| **Create a mask** | Ctrl+Shift+M | The current layer gets a mask that shows only the object |
| **Adjust the selection...** | | A window to [change its edges](#adjust-the-selection) |

The line at the bottom of the panel tells you what happened, or what to do.

The mask does not erase anything: paint on it to correct it, or delete it to get the whole layer back. If the object is
spread over several layers, put them in a group and click the group first.

**Method** sets how the buttons find the object: [AI or colours](#ai-or-colours). The shortcuts always use the AI.

**Layers** sets **which layers are used to find the object**:

- **All layers:** the image as you see it.
- **Current layer:** only this layer (or group), even if others hide it.
- **Current layer and below:** ignores everything above, such as line art or effects.

Panel hidden? Tick it in *Settings > Dockers > Object Select*. The same actions are in *Tools > Scripts*, and you can add them
to a toolbar with *Settings > Configure Toolbars*.

To change the shortcuts: *Settings > Configure Krita > Keyboard Shortcuts*, then search for "Object Select".

### Adjust the selection

This button works on any selection, even one made without the plugin. The preview shows in red what is not selected; click it to
see the edges at full size.

- **Grow / shrink:** adds pixels all around, or removes some. Shrink by 1 or 2 pixels to hide a line of background.
- **Smooth:** removes bumps and rounds the corners.
- **Feather:** makes the edge soft.
- **Contrast:** makes a soft edge harder.

To get a mask with these edges, adjust the selection first, then use Krita's own *Transparency Mask* on the layer. **Create a
mask** would look for the object again.

### AI or colours?

| | Best for | How it uses your selection |
|---|---|---|
| **AI** | Most cases, busy backgrounds | Only the rectangle around it, so a quick shape is enough |
| **Colours** (GrabCut) | Objects whose colours differ from the background | Never selects anything outside it, so a lasso close to the object helps |

If one gives a poor result, undo and try the other.

## Current limits

- One object at a time.
- Fine details such as hair or fur are not cut out strand by strand.
- Windows only, and not in Krita 6 yet.

## If something goes wrong

| Message | What to do |
|---|---|
| *First draw a selection...* | Draw a selection on the canvas before running the plugin. |
| *No object found...* | Draw the selection closer to the object, or try the other method. |
| *The colour method (GrabCut) needs some background...* | The selection covers the whole image. Make it smaller, or use the AI. |
| *Nothing is left of the selection...* | The selection is too small for these settings. Shrink or smooth it less. |
| *First click a layer...* | Click the layer to use in the Layers panel, then try again. |
| *A library is missing...* or *The AI model is missing...* | Restart Krita and import the plugin again. |
| *The AI needs Microsoft Visual C++...* | Install [Microsoft Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe) (free), then restart Krita. Until then, choose **Colours**. |
| *This version of Krita is not supported...* (`Install.bat`) | Install Krita 5.3. Krita 6 is not supported yet. |
| The menu entries are missing | Check that you have Krita 5.3, not Krita 6. Tick *Object Select* in *Settings > Configure Krita > Python Plugin Manager*, then restart Krita. |
| A shortcut does nothing | Set it again in *Settings > Configure Krita > Keyboard Shortcuts*: another plugin may use it. |

For anything else, open an [issue](https://github.com/NalouN/krita-object-select/issues) in English or French.

## For developers

Setup, tests and tools: [CONTRIBUTING.md](CONTRIBUTING.md). What changed: [CHANGELOG.md](CHANGELOG.md).

## Related projects

- [Krita Bridge](https://github.com/NalouN/painter-krita-bridge): paint over Substance 3D Painter textures in Krita, by the
  same author.

## Author

Made by **Jeremy Roman**, 3D artist at **Nosense Studio**: [naloun.com](https://www.naloun.com/) ·
[Gumroad](https://naloun.gumroad.com/)

Find it useful? A star on GitHub, a tip on Gumroad or some feedback (bugs, ideas, images that give a poor result) all help.

## License

[MIT](LICENSE) © Jeremy Roman. Free, including for commercial work. The AI model and the libraries have their own
licenses: see [THIRD_PARTY.md](THIRD_PARTY.md).

Independent, unofficial project, not affiliated with the Krita Foundation. Krita is a trademark of the Stichting Krita
Foundation.
