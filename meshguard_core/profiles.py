"""Built-in game-engine target profiles for MeshGuard."""

from __future__ import annotations

from meshguard_core.schema import EngineProfile

PROFILES: dict[str, EngineProfile] = {
    "unreal_5": EngineProfile(
        name="unreal_5",
        max_triangles=25_000,
        max_materials=3,
        default_export_format="fbx",
        collider_pattern="UCX_{name}_01",
        lod_pattern="{name}_LOD{level}",
    ),
    "unity": EngineProfile(
        name="unity",
        max_triangles=15_000,
        max_materials=2,
        default_export_format="fbx",
        collider_pattern="{name}_Collider",
        lod_pattern="{name}_LOD{level}",
    ),
    "godot_4": EngineProfile(
        name="godot_4",
        max_triangles=15_000,
        max_materials=2,
        default_export_format="glb",
        collider_pattern="{name}-colonly",
        lod_pattern="{name}_LOD{level}",
    ),
    "mobile": EngineProfile(
        name="mobile",
        max_triangles=3_500,
        max_materials=1,
        default_export_format="glb",
        collider_pattern="{name}_Collider",
        lod_pattern="{name}_LOD{level}",
    ),
}


def get_profile(name: str) -> EngineProfile:
    """Return a built-in engine profile by name or fail fast with a clear error."""
    key = name.strip().lower()
    if key not in PROFILES:
        valid = ", ".join(sorted(PROFILES))
        raise ValueError(f"Unknown engine profile '{name}'. Valid profiles: {valid}")
    return PROFILES[key]
