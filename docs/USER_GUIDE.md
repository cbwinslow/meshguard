# MeshGuard User Guide (`v0.2.0`)

**Author:** Blaine Winslow ([CloudCurio](https://github.com/cbwinslow/meshguard))  
**Supported Platforms:** Blender 4.0+ on Windows, macOS, and Linux (100% pure Python, 100% offline)

> **Want a 10-second install?** See [INSTALL_WITH_AI.md](INSTALL_WITH_AI.md) for the 1-command terminal installer (`scripts/install_meshguard.py`) and copy-paste AI Agent install prompt!

---

## 1. Installation in Blender

1. Download **`meshguard_pro-0.2.0.zip`** (Pro) or **`meshguard_free-0.2.0.zip`** (Free Linter).
2. Open Blender (`4.0+`).
3. Go to **`Edit → Preferences → Add-ons → Install...`**
4. Select the `.zip` file and click **Install Add-on**.
5. Check the box next to **Import-Export: MeshGuard Pro** (or **MeshGuard Free**).

---

## 2. Where to Find MeshGuard in Blender

MeshGuard integrates cleanly with standard Blender menus without cluttering your top toolbar:
- **3D Viewport Sidebar (`N`-Panel):** Press `N` in the 3D Viewport and click the **MeshGuard** tab. Click **Help & Quick-Start Guide** at the top anytime for built-in offline instructions.
- **Object Menu:** `Object → MeshGuard` (`Inspect`, `Highlight Defects`, `1-Click Auto-Fix`, `Restore Original`, `Export Game-Ready`, `Help & Quick-Start Guide`).
- **Export Menu:** `File → Export → MeshGuard Game-Ready (.glb / .fbx)`.

---

## 3. Core Workflow (3 Clicks)

1. **Import your messy 3D model** (`.glb`, `.fbx`, `.obj`, AI prop from Meshy/Tripo/Hunyuan3D, 3D scan, or kitbash asset).
2. **Pick your Target Game Engine** (`Godot 4`, `Unreal Engine 5`, `Unity`, or `Mobile / Quest`) and click **Inspect Scene**.
   - Review your live **`0–100 (Grade A–F)`** report card and triangle budget indicator.
   - *(Optional)* Click **Highlight Defects** to jump straight into Edit Mode with broken edges and loose vertices selected.
3. Click **1-Click Auto-Fix**, then **Export Game-Ready**.
   - Your untouched original mesh is automatically saved in a hidden **`_MeshGuard_Backup`** collection.
   - Changed your mind? Click **Restore Original** in the panel to immediately revert your mesh, transforms, and modifiers back to their untouched original state.
   - Check the **Before → After** score jump, polygon reduction indicator, elapsed time, and plain-English defect descriptions right in the panel.

---

## 4. Advanced Tuning Controls (Pro)

Expand **Advanced Tuning** in the MeshGuard sidebar whenever you want finer control:

| Control | Default | When to Change It |
| :--- | :--- | :--- |
| **Custom Triangle Budget** | Profile default | Hero props (raise to `25,000–50,000`) or background clutter (lower to `500–2,000`). |
| **Pivot Mode** | `Bottom-Center` | Use `Bottom-Center` for furniture/crates on floors, `Center` for weapons/pickups, or `Keep Original` for modular kit pieces. |
| **Auto-Fill Open Holes** | `On` | Turn **Off** for intentionally hollow/open shells (e.g., open-visor helmets, capes, hollow cups). |
| **LOD1 / LOD2 Ratios** | `50%` / `25%` | Adjust distance simplification aggressiveness per asset. |
| **Auto Re-Bake Textures** | `On` (`1024px`) | Automatically bakes Albedo + Roughness + Normal maps from `_MeshGuard_Backup` when decimation runs. Use `256px`/`512px` for mobile or `2048px` for hero props. |
| **Bake Device (Pro)** | `Auto (GPU)` | Uses NVIDIA (`OptiX`/`CUDA`), AMD (`HIP`), Apple Silicon (`Metal`), or Intel (`OneAPI`) GPU acceleration, with automatic self-healing fallback to CPU if an older GPU driver produces blank bakes. |
| **Pack ORM Map (Pro)** | `Off` | Packs **O**cclusion (R), **R**oughness (G), and **M**etallic (B) into a single `_ORM` texture — the native Unreal Engine 5 & Godot 4/glTF standard (cuts PBR VRAM by 3×). |
| **Rigged Mesh Protection** | `Automatic` | Automatically detects Armature-parented or skinned character meshes and protects skeletons, `ARMATURE` modifiers, and vertex weights during Auto-Fix. |

---

## 5. Engine Import Cheat Sheet

- **Godot 4 (`.glb`):** Drag the exported `.glb` into your Godot project. Meshes ending in `-colonly` automatically become static physics colliders; `_LOD1`/`_LOD2` are preserved cleanly.
- **Unreal Engine 5 (`.fbx`):** Import with **Auto Generate Collision = Off** so Unreal automatically binds your `UCX_<Name>_01` convex collider.
- **Unity (`.fbx`):** Drop into `Assets/`. Attach a `MeshCollider` to `<Name>_Collider` (Convex = On) and disable its `MeshRenderer`.

---

## 6. Heavy Scenes & Million-Polygon Models

MeshGuard automatically activates its **Fast Mega-Mesh Pipeline** when inspecting or repairing massive assets (100k–1M+ triangles) or large multi-object scenes:
- **Vectorized bounding-box math** (`numpy` + `foreach_get`) and **single-BMesh inspection** cut memory overhead by 66%.
- **Pre-decimation collapse** reduces 1,000,000+ triangle sculpts down to budget in C++ before running topology cleanup.
- **Verified Benchmarks (Blender 4.0.2):**
  - **1,000 separate objects:** Inspect in **1.06s**; 25-object batch Auto-Fix in **2.88s**.
  - **5,000 separate objects (60,000 tris):** Inspect all 5,000 objects in **8.44s**.
  - **1,054,152-triangle mesh (>1M polys):** Inspect in **1.00s**; Auto-Fix to 13,800 tris in **23.37s**; `.glb` export in **0.47s**.

---

## 7. Troubleshooting & Local Logs

MeshGuard never phones home or sends telemetry. All operations write a local diagnostic log to:
- **Linux / macOS:** `/tmp/meshguard_last_run.log`
- **Windows:** `%TEMP%\meshguard_last_run.log`

If an export or bake fails, MeshGuard reports the exact error in Blender's status bar and writes the full traceback to `meshguard_last_run.log` for quick debugging.
