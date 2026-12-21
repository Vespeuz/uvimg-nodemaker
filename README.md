# UVIMG NodeMaker

A small Blender add-on that adds a connected **UV Map → Image Texture** node pair to every unique material on the active mesh object.

Useful when you want the same image and UV setup across all materials at once — without touching anything already in your node trees.

- Blender 3.6 LTS, 4.x, and 5.2 (tested on 5.2 LTS)
- Single Python file, no dependencies
- Never moves, reconnects, or deletes existing nodes or UV maps

## Install

1. Download [`uvimg_nodemaker.zip`](https://github.com/Vespeuz/uvimg-nodemaker/releases/latest/download/uvimg_nodemaker.zip)
2. In Blender, go to **Edit → Preferences → Add-ons → Install from Disk...**
3. Select the zip, then enable **UVIMG NodeMaker**

Or zip the `uvimg_nodemaker/` folder yourself and install that.

## Use

1. Select a mesh object in **Object Mode**
2. Press **N** in the 3D Viewport, open the **Material Tools** tab
3. Pick your UV Map and Image settings
4. Click **Add Nodes to All Materials**

Each material gets:

- one **UV Map** node
- one **Image Texture** node, connected to the UV node
- both placed to the left of your existing nodes and left selected

The new Image Texture is intentionally **not** connected to your shader — wire it in only where you want it.

## Options

| Section | Mode | What it does |
|:--|:--|:--|
| **UV Map** | Use Existing | Reuses a UV map already on the mesh |
| | Create New | Creates one new UV map and uses it in every new UV Map node |
| **Image** | Create New | Creates one blank image (name, width, height) shared by every new Image Texture node |
| | Use Existing | Assigns an image already loaded in the blend file |

The chosen UV map is made active after the run.

## Removing

- **Delete Add-on Nodes** — removes only UV Map and Image Texture nodes created by this add-on. Your own nodes are untouched.
- **Delete Add-on UV Maps** — removes only UV maps this add-on created, matched by exact recorded name (no prefix guessing). UV maps from versions before 1.2.1 are left alone. Images are kept.

## Good to know

- Each material is processed once, even if it's used in several slots
- Materials without nodes get node use enabled
- Library-linked (read-only) materials are skipped
- Clicking **Add Nodes to All Materials** again adds another pair; earlier ones are left as they are
- Blender 5.2 quirk handled in 1.2.2: creating a UV layer can return `None` even on success, so the add-on finds the new layer and uses its real (possibly auto-suffixed) name

## Repo

```
uvimg_nodemaker/__init__.py   the add-on
README.md                     this file
```

**Version:** 1.2.2
