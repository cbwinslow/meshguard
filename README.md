# MeshGuard (`v0.2.0`) — Game-Ready 3D Asset Linter & Blender Auto-Fixer

![MeshGuard Pro v0.2.0 Hero Banner](docs/assets/hero_banner.png)

**By Blaine Winslow / CloudCurio**  
*Stop guessing why your 3D models break in Unreal Engine 5, Unity, and Godot 4.*

MeshGuard is an open-core **3D Asset Quality Gate & 1-Click Blender Auto-Fixer** for messy 3D models—whether they come from AI 3D generators (Meshy, Tripo, Hunyuan3D), 3D scans, sculpts, or downloaded asset packs.

- **MeshGuard Free (`meshguard_core/` — MIT License):** A 10-rule Game-Ready Asset Linter that grades any `.glb`, `.gltf`, `.fbx`, `.obj`, or `.blend` model from **0 to 100 (`A`–`F`)**, runs in **Blender, CLI, and GitHub Actions CI/CD**, and outputs JSON v1.0 or Markdown report cards.
- **MeshGuard Pro (`meshguard_addon/` — Blender 4.0+ Add-on):** Clean Simple/Pro Blender sidebar + menu add-on with offline 4-tab Help, 1-click **Restore Original** backup, **GPU-accelerated PBR + ORM channel packing** (with self-healing CPU fallback), **4 collider shapes** (`UCX_`/`UBX_`/`USP_`/`UCP_`), **Rigged Character protection**, **Batch Folder CLI**, and verified `.glb` / `.fbx` export.

---

## Real Before vs. After Proof (Auto-Repair + PBR Re-Bake)

![BoomBox Before vs. After — 40/100 to 100/100 Grade A](docs/assets/before_after_boombox.png)

![DamagedHelmet Before vs. After — 79% Poly Reduction](docs/assets/before_after_helmet.png)

<p align="center">
  <img src="docs/assets/meshguard_demo.gif" alt="MeshGuard Pro 360 Turntable Demo" width="420" />
</p>

---

## Verified Real-World PBR Benchmark

Tested headlessly in Blender 4.0.2 on real open-licensed Khronos PBR `.glb` models, then **re-imported from scratch** to verify the exported file itself:

| Real 3D Model | Engine Target | Before | After Auto-Fix & Re-Bake | Re-Imported Export |
| :--- | :--- | :--- | :--- | :--- |
| `Avocado.glb` | `godot_4` (`.glb`) | `70/100` (682 tris) | **`100/100`** (718 tris) | **`100/100` PASS** |
| `BarramundiFish.glb` | `mobile` (`.glb`) | `65/100` (3,864 tris) | **`100/100`** (3,220 tris, 2 baked maps) | **`100/100` PASS** |
| `BoomBox.glb` | `mobile` (`.glb`) | `40/100` (6,036 tris) | **`100/100`** (3,220 tris, 2 baked maps) | **`100/100` PASS** |
| `Duck.glb` | `godot_4` (`.glb`) | `90/100` (4,212 tris) | **`100/100`** (4,212 tris) | **`100/100` PASS** |
| `Lantern.glb` | `unreal_5` (`.fbx`) | `60/100` (5,394 tris) | **`100/100`** (5,092 tris) | **`100/100` PASS** |
| `WaterBottle.glb` | `unity` (`.fbx`) | `70/100` (4,510 tris) | **`100/100`** (4,758 tris) | **`100/100` PASS** |
| **1,054,152-Poly Mega-Mesh** | `godot_4` (`.glb`) | `1,054,152 tris` (FAIL) | **`13,800 tris` (-98.7%)** | **1.00s inspect / 23.37s fix** |
| **5,000-Object Scene** | `godot_4` (`.glb`) | `5,000 objs / 60k tris` | **Linear O(N) scan** | **8.44s inspect** |

---

## Documentation Index

- **[10-Second Install & AI Agent Prompt](docs/INSTALL_WITH_AI.md)** — 1-command terminal installer (`scripts/install_meshguard.py`) or copy-paste prompt for Claude/Gemini/Cursor.
- **[User Guide](docs/USER_GUIDE.md)** — Blender installation, Sidebar & Menu workflow, Advanced Tuning controls, engine import cheat sheet, and troubleshooting.
- **[Architecture & Developer Reference](docs/ARCHITECTURE.md)** — Codebase map, 10-rule scoring rubric, CLI & GitHub Actions CI/CD, and release packaging.
- **[MVP Specification](docs/MVP_SPEC.md)** — v1.0 scope, engine profiles, and JSON v1.0 schema contract.
- **[Storefront Launch Kit](docs/LAUNCH_KIT.md)** — Store copy, pricing, 60-second demo script, and launch checklist.
- **[Market Strategy](docs/MARKET_STRATEGY.md)** · **[Competitor Audit](docs/COMPETITOR_AUDIT.md)** · **[Viability Report](docs/VIABILITY_REPORT.md)**

---

## Quick Start (CLI & Automated Tests)

Requires Python 3.10+, [`uv`](https://docs.astral.sh/uv/), and **Blender 4.0+**:

```bash
# Install dev environment
uv sync --extra dev

# Lint any 3D model from the terminal
uv run meshguard lint path/to/model.glb --profile godot_4

# Build both standalone Blender 4.0+ .zip packages
uv run python scripts/build_free_extension.py
uv run python scripts/build_addon_zip.py

# Run code lint + full automated headless Blender test suite
uv run ruff check .
uv run pytest
```

---

## Licensing

- **`meshguard_core/` & `MeshGuard Free`:** [MIT License](LICENSE) — Copyright (c) 2026 Blaine Winslow (CloudCurio).
- **`meshguard_addon/` (`MeshGuard Pro`):** [CloudCurio Commercial License](LICENSE-PRO.md).
