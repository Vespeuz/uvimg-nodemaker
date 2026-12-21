# UVIMG NodeMaker — Blender Add-on

Adds a new, connected **UV Map → Image Texture** node pair to every unique material assigned to the active mesh object.

Tested with Blender 5.2 LTS. Target compatibility: Blender 3.6 LTS, 4.x and 5.2.

## Repo layout

```
uvimg_nodemaker/__init__.py   the add-on (single file, no dependencies)
README.md                     this file
```

## Install

1. Download [`uvimg_nodemaker.zip`](https://github.com/Vespeuz/uvimg-nodemaker/releases/latest/download/uvimg_nodemaker.zip) from Releases — or zip the `uvimg_nodemaker` folder yourself.
2. Open **Edit → Preferences → Add-ons**.
3. Choose **Install from Disk...** and select `uvimg_nodemaker.zip`.
4. Enable **UVIMG NodeMaker**.

## Use

1. Select a mesh object and switch to **Object Mode**.
2. In the 3D Viewport, press **N**.
3. Open the **Material Tools** tab.
4. Configure the UV Map and Image sections.
5. Click **Add Nodes to All Materials**.
6. To remove the generated node pairs later, click **Delete Add-on Nodes**.
7. To remove UV maps created by this version of the add-on, click **Delete Add-on UV Maps**.

## Settings

### UV Map

- **Use Existing:** select a UV map from the active mesh.
- **Create New:** enter a name and create one UV map used by all new UV Map nodes.

### Image

- **Create New:** enter the image name, width, and height. One image is created and shared by all newly added Image Texture nodes.
- **Use Existing:** select an image already loaded in Blender.

## Safety behavior

The add-on does not move, replace, reconnect, or delete existing nodes or links. Its only shader-tree changes are:

1. Add one UV Map node.
2. Add one Image Texture node.
3. Connect the new UV output to the new Image Texture Vector input.
4. Assign the configured image to the new Image Texture node.

The new Image Texture is intentionally left disconnected from the existing shader.

After creation, all existing nodes are unselected and only the newly created UV Map and Image Texture nodes remain selected in each processed material.

## Delete functions

**Delete Add-on Nodes** removes only UV Map and Image Texture nodes carrying the add-on's internal creation marker (`muvin_created`). Original nodes are never deleted or modified.

**Delete Add-on UV Maps** strictly removes only UV maps whose exact names were recorded when UVIMG NodeMaker created them. It does not use prefixes, suffix patterns, or name guessing. Original and untracked UV maps are always preserved.

For safety, UV maps created by versions older than 1.2.1 are treated as untracked and will not be automatically deleted. Images are also retained.

## Notes

- Every unique material assigned through the object's material slots is processed once.
- If the same material is used in multiple slots, it receives only one new node pair per execution.
- If a material does not yet use nodes, Blender node use is enabled so the requested nodes can be added.
- Library-linked, read-only materials are skipped.
- Running the add-on again adds another node pair without altering the previous one.
- The configured UV map is made active after execution, whether it was newly created or selected from the existing UV maps.
- Newly created UV maps are recorded on the mesh for strict, add-on-only deletion.
- Existing, original, renamed, and otherwise untracked UV maps are never deleted.
- Only the node pair from the latest execution is selected; existing nodes are unselected.
- In Blender 5.2, the UV-layer creation API can return `None` even when the layer was created. Version 1.2.2 detects the created layer safely and uses its actual (possibly auto-suffixed) name.

## Version

**1.2.2**
