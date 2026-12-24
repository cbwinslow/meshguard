"""Plain-English offline Help, Quick-Start Guide, and Rule Glossary for MeshGuard.

Displayed inside Blender via the Help & Guide popup (`meshguard.help`) and used to give
beginners clear, jargon-free guidance without needing internet access or external docs.
"""

from __future__ import annotations

QUICK_START_STEPS: tuple[tuple[str, str], ...] = (
    (
        "1. Import or Select Your 3D Model",
        "Go to File -> Import (.glb, .fbx, or .obj) and click your model in the 3D Viewport. "
        "MeshGuard works on 1 active object, a group of selected objects, or the whole scene.",
    ),
    (
        "2. Pick Your Target Game Engine",
        "Choose Godot 4, Unreal Engine 5, Unity, or Mobile / Quest. Each preset automatically "
        "sets safe triangle budgets, material limits, collision naming, and export format.",
    ),
    (
        "3. Click 'Inspect' (Free Health Check)",
        "MeshGuard grades your model from 0 to 100 (A-F) across 10 game-readiness checks and "
        "lists every defect in plain English. Click 'Highlight Defects' to see broken edges.",
    ),
    (
        "4. Click '1-Click Auto-Fix' -> 'Export Game-Ready'",
        "MeshGuard saves an untouched backup in '_MeshGuard_Backup', fixes geometry/normals/"
        "pivots/UVs, reduces polycount, re-bakes textures, adds LODs & colliders, and exports. "
        "Use 'Restore Original' anytime to undo back to your untouched backup.",
    ),
)

# rule_id -> (Friendly Name, Why It Matters, What Auto-Fix Does)
RULE_HELP: dict[str, tuple[str, str, str]] = {
    "MESH_TRI_BUDGET": (
        "Too Many Triangles",
        "High-poly AI models (50k-1M+ tris) lag game engines and drain battery/FPS.",
        "Reduces polycount under budget while preserving silhouette and re-baking detail maps.",
    ),
    "MESH_NON_MANIFOLD": (
        "Holes or Broken Edges",
        "Open cracks, double edges, or T-junctions break lighting, physics, and 3D printing.",
        "Welds duplicate vertices and patches open boundary holes "
        "(disable 'Auto-Fill' for hollow shells).",
    ),
    "MESH_INVERTED_NORMALS": (
        "Inside-Out Faces",
        "Flipped face normals look invisible or see-through once imported into a game engine.",
        "Recalculates every face normal outward so surfaces render solidly.",
    ),
    "MESH_LOOSE_GEOMETRY": (
        "Floating Debris / Loose Vertices",
        "Stray dots and tiny floating crumbs waste memory and break collision bounds.",
        "Deletes loose vertices/edges and removes micro floating dust islands (<1% area).",
    ),
    "MESH_DEGENERATE_FACES": (
        "Zero-Area Sliver Faces",
        "Flat/collapsed triangles cause black shading artifacts and texture bake glitches.",
        "Dissolves and removes zero-area sliver faces safely.",
    ),
    "TRANSFORM_UNAPPLIED": (
        "Unapplied Scale or Rotation",
        "Unapplied transforms make props import sideways, upside-down, or 100x too huge/tiny.",
        "Applies scale/rotation cleanly to (1,1,1) / (0,0,0) and unparents cleanly.",
    ),
    "TRANSFORM_PIVOT": (
        "Off-Center Pivot / Origin",
        "A misplaced origin makes props float in mid-air or sink through game floors.",
        "Snaps pivot to bottom-center (or center) cleanly without stacking multi-object scenes.",
    ),
    "UV_MISSING_OR_OVERLAP": (
        "Missing UV Map",
        "Without a UV map, game engines cannot wrap color, roughness, or normal textures.",
        "Generates a clean Smart UV unwrap ready for game engines and PBR texture baking.",
    ),
    "MATERIAL_SLOTS": (
        "Too Many / Empty Material Slots",
        "Extra materials multiply draw calls and slow rendering; empty slots cause pink errors.",
        "Removes empty slots and consolidates materials to your target engine's limit.",
    ),
    "ENGINE_EXTRAS": (
        "Missing LODs or Collision Mesh",
        "Games need simplified LODs for distance and a lightweight collider for physics.",
        "Generates hidden LOD1/LOD2 meshes and a wireframe engine-named collision cage.",
    ),
}

ENGINE_TIPS: tuple[tuple[str, str], ...] = (
    (
        "Godot 4 (.glb)",
        "Drag the exported .glb into res://. Godot auto-detects '-colonly' as a physics collider.",
    ),
    (
        "Unreal Engine 5 (.fbx)",
        "Import into Content Browser and uncheck 'Auto Generate Collision' so UE5 uses 'UCX_'.",
    ),
    (
        "Unity (.fbx)",
        "Drop into Assets/. Attach a MeshCollider to '_Collider' and disable its MeshRenderer.",
    ),
    (
        "Mobile / Quest (.glb)",
        "Targets <= 3,500 tris and 1 material for smooth 72-120 FPS standalone VR & mobile games.",
    ),
)

TROUBLESHOOTING_TIPS: tuple[tuple[str, str], ...] = (
    (
        "Don't like the Auto-Fix result?",
        "Your untouched original is always stored in the hidden '_MeshGuard_Backup' collection. "
        "Click 'Restore Original' in the MeshGuard panel to revert immediately.",
    ),
    (
        "Where did my exported file go?",
        "Saved .blend files export to a 'meshguard_exports' folder next to your .blend file. "
        "Unsaved scenes export to your system Temp folder (shown under 'Last Export').",
    ),
    (
        "Working with a huge model (500k - 2M+ tris)?",
        "MeshGuard automatically switches to its Fast Mega-Mesh pipeline so huge sculpts/scans "
        "inspect and repair cleanly. Turn off 'Auto Re-Bake Textures' for instant draft passes.",
    ),
    (
        "My model is intentionally hollow (cup, cape, room)?",
        "Expand 'Advanced Tuning' and uncheck 'Auto-Fill Open Holes' so MeshGuard keeps "
        "intentional openings intact.",
    ),
)


def wrap_text_for_ui(text: str, max_chars: int = 44) -> list[str]:
    """Word-wrap plain text into short lines that never clip inside Blender's sidebar."""
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        if len(current) + 1 + len(word) <= max_chars:
            current = f"{current} {word}"
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines
