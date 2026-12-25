# Changelog

## Unreleased

- New: *Adjust the selection...*, in the panel. Grow, shrink, smooth or feather any selection, with a preview.
- Fixed: with the colour method (GrabCut), the result could go a few pixels outside your selection, mostly on large images.

## 1.3.3

- Fixed: the outline of the new selection was not drawn on the image after *Select the object*.

## 1.3.2

- The panel shows the version of the plugin, at the bottom right.

## 1.3.1

- When the AI cannot start because Microsoft Visual C++ is missing or too old, the message says so, with a link to install it.
- `Install.bat` refuses Krita 6, which is not supported yet, instead of installing a plugin that cannot start.
- The usage data that ONNX Runtime (the library that runs the AI) can send to Microsoft through Windows is turned off.

## 1.3.0

- A small (!) in the panel tells you when a new version is out, and how to install it. To know this, the panel asks GitHub for
  the latest version number, at most once a day.

## 1.2.0

- Easier to install: paste the address of the project in Krita, with nothing to download first.
- Simpler *Object Select* panel: one main button, a button for the mask, and a choice between AI and colours.
- The panel can also create a mask by colour.
- The panel shows what happened, or what to do, in the panel itself instead of a separate window.

## 1.1.0

- New action: *Object Select: Add Mask (AI)* masks the current layer in one step.
- New *Object Select* panel with a button for each action, and icons for toolbars.
- Choose what the plugin looks at: all layers, the current layer, or the current layer and those below.
- Default shortcuts: Ctrl+Shift+O for the selection, Ctrl+Shift+M for the mask.
- Krita can import the zip by itself: no need to extract it or to run `Install.bat`.
- Smaller download.
- Fixed: the AI version could also select specks far from the object.

## 1.0.0

First public version.

- Object Select (AI), with MobileSAM, and Object Select (GrabCut).
- 8-bit and 16-bit documents.
- One-click installer that works offline.
- Interface in English and French.
