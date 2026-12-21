<!-- markdownlint-disable MD032 MD033 -->
# 🔥 **UVIMG NodeMaker**

<p align="center">
  <a href="https://github.com/Vespeuz/uvimg-nodemaker/releases/latest">
    <img width="100%" src="assets/banner.svg" alt="UVIMG NodeMaker — UV Map to Image Texture, every material, one click">
  </a>
</p>

<p align="center">
  <a href="https://github.com/Vespeuz/uvimg-nodemaker/releases/latest"><img src="https://img.shields.io/badge/VERSION-1.2.2-FF5A1C?style=for-the-badge" alt="Version 1.2.2"></a>
  <img src="https://img.shields.io/badge/BLENDER-3.6%20LTS%20%7C%204.x%20%7C%205.2-F5792A?style=for-the-badge&logo=blender&logoColor=white" alt="Blender 3.6 LTS, 4.x, 5.2">
  <img src="https://img.shields.io/badge/SINGLE%20FILE-NO%20DEPENDENCIES-2F81F7?style=for-the-badge&logo=python&logoColor=white" alt="Single file, no dependencies">
  <img src="https://img.shields.io/badge/NON--DESTRUCTIVE-NODES%20STAY%20SAFE-2EA043?style=for-the-badge" alt="Non-destructive">
</p>

---

## 🤔 **What is this add-on all about?**

**UVIMG NodeMaker** adds a connected **UV Map → Image Texture** node pair to every unique material on the active mesh object — in one click.

* **One click, every material** — no more repeating the same node setup by hand.
* **Non-destructive on purpose** — it never moves, reconnects, or deletes your existing nodes or UV maps.
* **One tiny Python file** — zero dependencies, zero bloat, easy to read before you install it.
* **Runs where you do** — built for Blender 3.6 LTS, 4.x, and 5.2 (tested on 5.2 LTS).

---

## ⚡ **Installation**

1. **[Download `uvimg_nodemaker.zip`](https://github.com/Vespeuz/uvimg-nodemaker/releases/latest/download/uvimg_nodemaker.zip)**
2. Open **Edit → Preferences → Add-ons**
3. Click **Install from Disk...** and pick the zip
4. Enable **UVIMG NodeMaker**

> 💡 _Prefer doing it by hand? Zip the `uvimg_nodemaker/` folder yourself and install that instead._

---

## 🚀 **Quick start**

1. Select a mesh object in **Object Mode**
2. Press **N** in the 3D Viewport and open the **Material Tools** tab
3. Choose your **UV Map** and **Image** settings
4. Hit **Add Nodes to All Materials**

**Every material gets:**

* a **UV Map** node
* an **Image Texture** node wired to it
* both placed left of your existing nodes and left selected

> ⚠️ _The new Image Texture is intentionally **not** connected to your shader — wire it in only where you actually want it._

---

## ⚙️ **Options**

| Section | Mode | What it does |
|:--|:--|:--|
| **UV Map** | Use Existing | Reuses a UV map that already exists on the mesh |
| | Create New | Creates one new UV map and uses it in every new UV Map node |
| **Image** | Create New | Creates one blank image (name, width, height) shared by every new Image Texture node |
| | Use Existing | Assigns an image that's already loaded in the blend file |

_The chosen UV map is made active after the run._

---

## 🧹 **Cleaning up**

* **Delete Add-on Nodes** — removes only the UV Map and Image Texture nodes this add-on created. Your own nodes are untouched.
* **Delete Add-on UV Maps** — removes only UV maps this add-on created, matched by exact recorded name (no prefix guessing). UV maps from versions before 1.2.1 are left alone, and images are kept.

---

## 📝 **Good to know**

* Each material is processed **once**, even if it's used in several slots.
* Materials that don't use nodes yet get node use enabled automatically.
* Library-linked (read-only) materials are skipped.
* Running **Add Nodes to All Materials** again adds another pair — earlier ones stay exactly as they were.
* **Blender 5.2 quirk, fixed in 1.2.2:** creating a UV layer can return `None` even when it worked, so the add-on finds the new layer and uses its real name (including any auto-suffix).

---

## 📦 **Repo**

```text
uvimg-nodemaker
├── assets
│   └── banner.svg          the banner up top
├── uvimg_nodemaker
│   └── __init__.py         the whole add-on
├── .gitignore
└── README.md
```

---

## 🐛 **Found a bug? Got an idea?**

Open an issue → **[github.com/Vespeuz/uvimg-nodemaker/issues](https://github.com/Vespeuz/uvimg-nodemaker/issues)**

**Version 1.2.2** · Made with ❤️ by **[Vespeuz](https://github.com/Vespeuz)**
