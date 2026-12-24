# MeshGuard Architecture & Developer Reference (`v0.1.0`)

**Company:** CloudCurio | **Author:** Blaine Winslow  
**License:** Open-Core — MIT ([LICENSE](../LICENSE)) for `meshguard_core/` & `MeshGuard Free`; Commercial ([LICENSE-PRO.md](../LICENSE-PRO.md)) for `meshguard_addon/` Pro distributions.

---

## 1. Open-Core Module Map

```text
meshguard/
├── meshguard_core/                  # MIT Open-Source Core (zero Blender UI dependency)
│   ├── schema.py                    # JSON v1.0 dataclasses: LintReport, LintIssue, AssetMetrics, EngineProfile
│   ├── profiles.py                  # Built-in profiles: unreal_5, unity, godot_4, mobile
│   ├── scoring.py                   # Pure-Python 10-rule scoring rubric + Markdown report formatter
│   ├── blender_inspector.py         # Headless & in-Blender bmesh geometry/transform/UV/material inspector
│   ├── blender_runner.py            # Fail-fast subprocess wrapper for `blender --background --factory-startup`
│   ├── logging_utils.py             # Offline local logger + pre-flight parameter guardrails
│   └── cli.py                       # `meshguard lint` CLI entry point (exit 0 = PASS, 1 = FAIL)
├── meshguard_addon/                 # Commercial Blender 4.0+ Add-on (pure Python bpy/bmesh)
│   ├── __init__.py                  # bl_info + menu & panel registration + standalone .zip import guard
│   ├── properties.py                # Scene PropertyGroups (settings, Advanced Tuning, live report card)
│   ├── operators.py                 # Inspect, Highlight Defects, 1-Click Auto-Fix, Engine Export operators
│   ├── ui.py                        # Single-tab N-panel UI + Object/Export menu integrations
│   ├── repair.py                    # Non-destructive backup, scale-aware bmesh cleanup, decimation, UVs
│   └── packaging.py                 # Cycles CPU High-to-Low PBR bake, LODs, convex colliders, GLB/FBX export
├── scripts/
│   ├── build_addon_zip.py           # Builds self-contained dist/meshguard_pro-0.1.0.zip
│   ├── build_free_extension.py      # Builds MIT dist/meshguard_free-0.1.0.zip + blender_manifest.toml
│   └── run_real_world_benchmark.py  # Multi-asset real PBR stress benchmark + re-import verifier
└── tests/                           # Automated pytest suite (unit + headless Blender 4.0+ E2E)
```

---

## 2. The 10-Rule Game-Readiness Rubric

Implemented deterministically in [meshguard_core/scoring.py](../meshguard_core/scoring.py):

| Rule ID | Severity | Deduction | What It Catches |
| :--- | :---: | :-: | :--- |
| `MESH_TRI_BUDGET` | `ERROR` | `-20` | Triangles exceed target engine profile limit |
| `MESH_NON_MANIFOLD` | `ERROR` | `-15` | Holes, open boundaries, or broken seams (welded copy avoids glTF seam false positives) |
| `MESH_INVERTED_NORMALS` | `ERROR` | `-15` | Faces pointing inside-out (invisible in game engines) |
| `MESH_LOOSE_GEOMETRY` | `WARNING` | `-10` | Stray loose vertices or micro floating debris islands (`< 1%` area of main shell) |
| `MESH_DEGENERATE_FACES` | `WARNING` | `-5` | Scale-aware zero-area sliver triangles |
| `TRANSFORM_UNAPPLIED` | `ERROR` | `-10` | Unapplied scale or Euler/Quaternion rotation |
| `TRANSFORM_PIVOT` | `WARNING` | `-5` | Origin/pivot floating away from mesh bounds or world origin |
| `UV_MISSING_OR_OVERLAP` | `ERROR` | `-10` | Missing UV map (blocks texturing and baking) |
| `MATERIAL_SLOTS` | `WARNING` | `-5` | Empty material slots or material count exceeding engine draw-call budget |
| `ENGINE_EXTRAS` | `WARNING` | `-5` | Missing LOD meshes (`_LOD1`/`_LOD2`) or engine collision mesh |

---

## 3. CLI & GitHub Actions CI/CD Usage

### Local CLI
```bash
uv sync --extra dev
uv run meshguard lint path/to/model.glb --profile godot_4 --format markdown
uv run meshguard lint path/to/model.glb --profile unreal_5 --format json --output report.json
```

### Automated CI/CD Quality Gate
Copy [.github/workflows/meshguard-lint.yml](../.github/workflows/meshguard-lint.yml) into any game repository to automatically fail Pull Requests when unoptimized or broken `.glb`/`.gltf`/`.fbx`/`.obj` files are committed.

---

## 4. Building Release Packages & Running Tests

```bash
# Build both standalone Blender 4.0+ .zip packages
uv run python scripts/build_free_extension.py
uv run python scripts/build_addon_zip.py

# Lint and run the full automated unit + headless Blender test suite
uv run ruff check .
uv run pytest
```
