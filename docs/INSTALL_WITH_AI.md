# Install MeshGuard in 10 Seconds (CLI, 1-Click Script, or AI Agent Prompt)

Whether you prefer Blender's GUI, a single terminal command, or asking your AI coding assistant (Claude, Gemini, Cursor, Codex, Antigravity) to set it up for you, choose the method below.

---

## Option 1: Copy-Paste AI Agent Prompt (Zero Blender Knowledge Needed)

Paste this prompt into **Claude Code, Gemini CLI, Antigravity, Cursor, or Codex**:

> Install the **MeshGuard** Blender add-on on my machine:
> 1. Clone `https://github.com/cbwinslow/meshguard.git` (or use my local `meshguard` folder).
> 2. Build the `.zip` package with `uv run python scripts/build_addon_zip.py` (Pro) or `uv run python scripts/build_free_extension.py` (Free).
> 3. Run `uv run python scripts/install_meshguard.py --enable` to auto-detect my Blender 4.0+ add-ons directory, extract MeshGuard, and enable it in Blender preferences.
> 4. Verify it loads cleanly with `blender --background --python-expr "import bpy; print('meshguard_pro' in bpy.context.preferences.addons)"`.

---

## Option 2: 1-Command Terminal Installer (Windows, macOS & Linux)

```bash
# 1. Build the latest self-contained .zip
uv run python scripts/build_addon_zip.py

# 2. Auto-detect Blender 4.0+ and install + enable MeshGuard Pro
uv run python scripts/install_meshguard.py --enable
```

To install into a custom Blender folder:
```bash
uv run python scripts/install_meshguard.py --zip dist/meshguard_pro-0.2.0.zip --addons-dir /path/to/blender/4.2/scripts/addons
```

---

## Option 3: Classic Blender GUI Install (No Terminal Required)

1. Download `meshguard_pro-0.2.0.zip` (or `meshguard_free-0.2.0.zip`).
2. Open Blender `4.0+` → **`Edit → Preferences → Add-ons → Install...`**
3. Select the `.zip` file and check the box next to **Import-Export: MeshGuard Pro**.
4. Press **`N`** in the 3D Viewport → click the **MeshGuard** tab → click **Help & Guide** anytime!
