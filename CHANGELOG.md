# Changelog — MeshGuard (CloudCurio)

All notable changes to **MeshGuard** are documented here.  
This project adheres to [Semantic Versioning](https://semver.org/).

---

## [0.2.0] — 2026-12-23

Major Pro superiority, beginner UX, GPU/ORM baking, batch automation, and million-polygon / 5,000-object scalability release.

### Added
- **Built-In Offline Help & Quick-Start Guide (`meshguard.help`):** 4-tab in-Blender popup (Quick Start, 10 Rules Glossary, Game Engines, Tips & FAQ), rich hover tooltips, live contextual sidebar alerts (empty scene, unsaved `.blend`, rigged mesh, heavy scene), and **Simple (Beginner) vs. Pro** UI mode toggle.
- **1-Click Restore Original (`meshguard.restore_backup`):** Reverts target meshes, transforms, and modifiers back to `_MeshGuard_Backup` and removes generated LOD/collider helpers.
- **GPU-Accelerated PBR Baking + Self-Healing CPU Fallback:** Auto-detects `OPTIX`/`CUDA`/`HIP`/`METAL`/`ONEAPI` in Cycles and automatically falls back to CPU if legacy/unsupported GPUs return blank bakes.
- **1-Click ORM Channel Packing (UE5 / Godot Standard):** Packs Ambient Occlusion (R), Roughness (G), and Metallic (B) into a single GPU-friendly `_ORM` texture.
- **Rigged / Skinned Character Protection:** Automatically detects Armature-parented or skinned meshes and preserves skeletons, `ARMATURE` modifiers, and vertex weights during Auto-Fix.
- **4 Selectable Physics Collider Shapes:** Convex Hull (`UCX_`), Bounding Box (`UBX_`), Sphere (`USP_`), and Capsule/Cylinder (`UCP_`) with automatic old-shape cleanup.
- **Batch Folder Auto-Fixer CLI (`meshguard batch`):** Repairs & exports entire folders of `.glb`/`.gltf`/`.fbx`/`.obj`/`.blend` files with per-file error isolation and `batch_report.csv` + `batch_report.md` summaries.
- **Engine-Safe Name Normalizer & Unused Animation Action Purge:** Cleans `.001` suffixes/illegal Windows chars and purges orphan `bpy.data.actions` that slow down FBX exports.
- **1-Click QA Report Export (`meshguard.export_report`) & Cross-Platform Installer (`scripts/install_meshguard.py` + `docs/INSTALL_WITH_AI.md`):** Auto-installs into Blender 4.0+ on Windows/macOS/Linux or via a copy-paste AI agent prompt.

### Performance & Reliability
- Cut peak BMesh RAM by 66% (single-BMesh inspection), vectorized bounding-box math with `numpy` + `foreach_get`, eliminated $O(N^2)$ selection/helper loops, added mega-mesh decimate-first path, and hardened against zero-vertex, 2-vert wire, microscopic (2mm), gigantic (150m), and 50-material adversarial meshes.
- **Verified Benchmarks (44/44 tests passing):** 1,000 objects inspected in **1.06s**; 5,000 objects inspected in **8.44s**; **1,054,152-triangle (>1M poly)** mesh inspected in **1.00s** and Auto-Fixed to 13,800 tris in **23.37s**.

---

## [0.1.0] — 2026-12-23

Initial public open-core release by **Blaine Winslow (CloudCurio)**.

### Added — MeshGuard Free (`meshguard_core/` & `MeshGuard Free` Extension, MIT License)
- **10-Rule Game-Ready Linter & `0–100` (`A`–`F`) Health Report Card** covering triangle budgets, non-manifold edges (glTF seam-aware), inverted normals, loose vertices & micro debris islands, scale-aware degenerate faces, unapplied scale/Euler/Quaternion transforms, pivot offset, missing UVs, material slot limits, and missing LODs/colliders.
- **4 Built-In Game Engine Profiles:** `godot_4`, `unreal_5`, `unity`, and `mobile`.
- **Headless CLI & CI/CD Quality Gate:** `meshguard lint <asset> --profile <engine> --format markdown|json` (exits `0` on PASS, `1` on FAIL) + ready-to-use `.github/workflows/meshguard-lint.yml`.
- **Standalone Blender 4.0+ Free Extension Package (`meshguard_free-0.1.0.zip`)** with `blender_manifest.toml` ready for `extensions.blender.org`.

### Added — MeshGuard Pro (`meshguard_addon/`, CloudCurio Commercial License)
- **Non-Destructive Safety Backup:** Automatically preserves untouched originals in `_MeshGuard_Backup`.
- **1-Click Auto-Repair & Scale-Aware Cleanup:** Unparents transform traps, resets quaternion/Euler rotations, welds seams without collapsing tiny props, removes micro floating debris, removes zero-area slivers, optionally patches holes, recalculates outward normals, snaps pivots (`Bottom-Center`, `Center`, or `Keep`), consolidates materials, decimates to budget, and generates clean Smart UVs.
- **Automatic High-to-Low PBR Texture Re-Bake:** Uses Cycles CPU to bake Albedo + Tangent Normal maps from the backup mesh onto the decimated low-poly mesh and packs them into exports.
- **Engine-Ready LODs, Colliders & Export:** Generates `LOD1`/`LOD2` and convex hull colliders (`UCX_` for Unreal 5, `-colonly` for Godot 4, `_Collider` for Unity/Mobile) and exports verified `.glb` / `.fbx` files.
- **Clean Blender UI & Menus:** Single-tab `MeshGuard` sidebar (`N`-panel) with collapsible Advanced Tuning, live Before → After indicators, **Highlight Defects** in Edit Mode, plus `Object → MeshGuard` and `File → Export → MeshGuard Game-Ready` menu entries.
- **Offline Guardrails & Local Logging:** Pre-flight parameter validation and local `meshguard_last_run.log` with zero telemetry.

### Verification
- `34/34` automated `pytest` tests passing (including clean-room `.zip` install tests in Blender 4.0.2).
- Stress-tested across **10 real-world open-licensed PBR `.glb` models** (`Avocado`, `BarramundiFish`, `BoomBox`, `Duck`, `Lantern`, `WaterBottle`, `DamagedHelmet`, `AntiqueCamera`, `CesiumMilkTruck`, `Corset`).
