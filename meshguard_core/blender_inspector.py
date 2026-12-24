"""Blender-embedded mesh inspector for MeshGuard.

Can be imported directly inside Blender (`inspect_scene_objects`) or executed headlessly:
    blender --background --factory-startup --python-exit-code 1 \
        --python meshguard_core/blender_inspector.py -- <asset_path> <profile> <output_json>
"""

from __future__ import annotations

import re
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

from meshguard_core.schema import AssetMetrics, LintReport
from meshguard_core.scoring import evaluate_metrics

_LOD_PATTERN = re.compile(r"_LOD[1-9]\d*$", re.IGNORECASE)
_COLLIDER_PREFIXES = ("UCX_", "UBX_", "USP_", "UCP_")
_COLLIDER_SUFFIXES = ("-colonly", "-col", "_collider", "_collision")
_BACKUP_COLLECTION_NAME = "_MeshGuard_Backup"

_TRANSFORM_EPS = 1e-4
_PIVOT_MARGIN = 0.05
_DEGENERATE_AREA_EPS = 1e-6
_MICRO_ISLAND_AREA_RATIO = 0.01
_MEGA_MESH_TRI_THRESHOLD = 250_000


def _mesh_bbox_bounds(mesh: bpy.types.Mesh) -> tuple[Vector, Vector] | None:
    """Compute local-space (min_vec, max_vec) using vectorized numpy foreach_get when available."""
    n_verts = len(mesh.vertices)
    if n_verts == 0:
        return None
    try:
        import numpy as np

        coords = np.empty(n_verts * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", coords)
        pts = coords.reshape((n_verts, 3))
        mins = pts.min(axis=0)
        maxs = pts.max(axis=0)
        return (
            Vector((float(mins[0]), float(mins[1]), float(mins[2]))),
            Vector((float(maxs[0]), float(maxs[1]), float(maxs[2]))),
        )
    except Exception:
        xs = [v.co.x for v in mesh.vertices]
        ys = [v.co.y for v in mesh.vertices]
        zs = [v.co.z for v in mesh.vertices]
        return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def _mesh_bbox_diagonal(mesh: bpy.types.Mesh) -> float:
    bounds = _mesh_bbox_bounds(mesh)
    if bounds is None:
        return 1.0
    min_v, max_v = bounds
    return max(1e-4, float((max_v - min_v).length))


def _is_backup_object(obj: bpy.types.Object) -> bool:
    cols = list(obj.users_collection)
    return bool(cols) and all(c.name == _BACKUP_COLLECTION_NAME for c in cols)


def _is_lod_helper(name: str) -> bool:
    return bool(_LOD_PATTERN.search(name))


def _is_collider_helper(name: str) -> bool:
    lower = name.lower()
    return name.startswith(_COLLIDER_PREFIXES) or lower.endswith(_COLLIDER_SUFFIXES)


def _count_debris_islands(bm: bmesh.types.BMesh) -> int:
    """Count micro floating debris islands (< 1% of largest island area).

    Legitimate multi-part props (e.g., bottle + cap, lantern frame + glass) are not penalized.
    Returns 1 + number_of_debris_islands (so 1 means clean, >1 means floating debris exists).
    """
    if not bm.faces:
        return 1 if bm.verts else 0
    bm.faces.ensure_lookup_table()
    bm.faces.index_update()
    visited: set[int] = set()
    island_areas: list[float] = []
    for face in bm.faces:
        if face.index in visited:
            continue
        area = 0.0
        queue: deque[bmesh.types.BMFace] = deque([face])
        visited.add(face.index)
        while queue:
            curr = queue.popleft()
            area += curr.calc_area()
            for edge in curr.edges:
                for linked in edge.link_faces:
                    if linked.index not in visited:
                        visited.add(linked.index)
                        queue.append(linked)
        island_areas.append(area)
    if len(island_areas) <= 1:
        return len(island_areas)
    max_area = max(island_areas)
    debris = sum(1 for a in island_areas if a < max_area * _MICRO_ISLAND_AREA_RATIO)
    return 1 + debris


def _count_inverted_faces_inplace(bm: bmesh.types.BMesh) -> int:
    """Detect faces whose normals flip when recalculated outward (mutates bm in-place)."""
    if not bm.faces:
        return 0
    bm.faces.ensure_lookup_table()
    orig_normals = [f.normal.copy() for f in bm.faces]
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()

    inverted = 0
    for orig, face in zip(orig_normals, bm.faces, strict=True):
        if orig.length > 1e-6 and face.normal.length > 1e-6 and orig.dot(face.normal) < -0.5:
            inverted += 1
    return inverted


def _has_unapplied_transform(obj: bpy.types.Object) -> bool:
    scale_bad = any(abs(s - 1.0) > _TRANSFORM_EPS for s in obj.scale)
    if obj.rotation_mode == "QUATERNION":
        q = obj.rotation_quaternion
        rot_bad = (
            abs(abs(q.w) - 1.0) > _TRANSFORM_EPS
            or abs(q.x) > _TRANSFORM_EPS
            or abs(q.y) > _TRANSFORM_EPS
            or abs(q.z) > _TRANSFORM_EPS
        )
    else:
        rot_bad = any(abs(r) > _TRANSFORM_EPS for r in obj.rotation_euler)
    return scale_bad or rot_bad


def _is_pivot_outside_bounds(obj: bpy.types.Object) -> bool:
    """Check if world location is far from origin or local origin sits outside mesh bounds."""
    if obj.location.length > _PIVOT_MARGIN:
        return True
    if not obj.bound_box:
        return False
    corners = [Vector(c) for c in obj.bound_box]
    min_x = min(c.x for c in corners) - _PIVOT_MARGIN
    max_x = max(c.x for c in corners) + _PIVOT_MARGIN
    min_y = min(c.y for c in corners) - _PIVOT_MARGIN
    max_y = max(c.y for c in corners) + _PIVOT_MARGIN
    min_z = min(c.z for c in corners) - _PIVOT_MARGIN
    max_z = max(c.z for c in corners) + _PIVOT_MARGIN
    return not (min_x <= 0.0 <= max_x and min_y <= 0.0 <= max_y and min_z <= 0.0 <= max_z)


def inspect_scene_objects(
    objects: list[bpy.types.Object],
    *,
    asset_name: str,
    source_path: str,
    profile: str = "godot_4",
) -> LintReport:
    """Inspect a list of Blender objects and return a MeshGuard LintReport."""
    mesh_objects = [o for o in objects if o.type == "MESH" and not _is_backup_object(o)]
    if not mesh_objects:
        raise ValueError(f"No mesh objects found in asset: {source_path}")

    has_lods = any(_is_lod_helper(o.name) for o in mesh_objects)
    has_collider = any(_is_collider_helper(o.name) for o in mesh_objects)

    primary_meshes = [
        o for o in mesh_objects if not _is_lod_helper(o.name) and not _is_collider_helper(o.name)
    ]
    if not primary_meshes:
        primary_meshes = mesh_objects

    total_tris = 0
    total_verts = 0
    total_non_manifold = 0
    total_inverted = 0
    total_loose_verts = 0
    total_islands = 0
    total_degenerate = 0
    total_materials = 0
    total_empty_mat_slots = 0
    all_have_uvs = True
    any_unapplied_transform = False
    any_pivot_outside = False

    for obj in primary_meshes:
        mesh = obj.data
        mesh.calc_loop_triangles()
        obj_tris = len(mesh.loop_triangles)
        total_tris += obj_tris
        total_verts += len(mesh.vertices)

        # Single-BMesh inspection (eliminates 3x RAM duplication). For mega-meshes (>250k tris),
        # skip heavy Python-level BFS/weld/recalc passes during lint so 1M+ poly assets stay fast.
        if obj_tris <= _MEGA_MESH_TRI_THRESHOLD:
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bm.verts.ensure_lookup_table()
            bm.edges.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            bm.verts.index_update()

            diag = _mesh_bbox_diagonal(mesh)
            weld_dist = min(1e-5, diag * 1e-5)
            degen_area = min(_DEGENERATE_AREA_EPS, (diag * diag) * 1e-9)

            total_loose_verts += sum(1 for v in bm.verts if len(v.link_edges) == 0)
            total_degenerate += sum(1 for f in bm.faces if f.calc_area() < degen_area)

            # Weld coincident seam/normal-split vertices in-place on our temporary BMesh so
            # topological checks don't false-positive on clean flat-shaded glTF/FBX meshes.
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=weld_dist)
            bm.verts.ensure_lookup_table()
            bm.edges.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            bm.verts.index_update()

            total_non_manifold += sum(1 for e in bm.edges if not e.is_manifold)
            total_islands = max(total_islands, _count_debris_islands(bm))
            total_inverted += _count_inverted_faces_inplace(bm)
            bm.free()
        else:
            # Fast mega-mesh path: exact poly/vert/mat/UV/transform/pivot counts + C-level BMesh
            # loose-vertex & non-manifold edge scan without multi-copy overhead.
            bm = bmesh.new()
            bm.from_mesh(mesh)
            total_loose_verts += sum(1 for v in bm.verts if len(v.link_edges) == 0)
            total_non_manifold += sum(1 for e in bm.edges if not e.is_manifold)
            total_islands = max(total_islands, 1 if bm.faces else 0)
            bm.free()

        total_materials += len(mesh.materials)
        total_empty_mat_slots += sum(1 for m in mesh.materials if m is None)
        if len(mesh.uv_layers) == 0:
            all_have_uvs = False
        if _has_unapplied_transform(obj):
            any_unapplied_transform = True
        if _is_pivot_outside_bounds(obj):
            any_pivot_outside = True

    metrics = AssetMetrics(
        triangles=total_tris,
        vertices=total_verts,
        non_manifold_edges=total_non_manifold,
        inverted_faces=total_inverted,
        loose_vertices=total_loose_verts,
        loose_islands=total_islands,
        degenerate_faces=total_degenerate,
        material_count=total_materials,
        has_uv_map=all_have_uvs,
        has_lods=has_lods,
        has_collider=has_collider,
        unapplied_transform=any_unapplied_transform,
        pivot_outside_bounds=any_pivot_outside,
        empty_material_slots=total_empty_mat_slots,
    )
    return evaluate_metrics(
        asset_name=asset_name,
        source_path=source_path,
        metrics=metrics,
        profile=profile,
    )


def load_asset_into_clean_scene(asset_path: Path) -> None:
    """Reset Blender to an empty scene and import the requested 3D asset file."""
    if not asset_path.is_file():
        raise FileNotFoundError(f"Asset file not found: {asset_path}")

    suffix = asset_path.suffix.lower()
    if suffix == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(asset_path))
        return

    bpy.ops.wm.read_factory_settings(use_empty=True)
    if suffix in {".glb", ".gltf"}:
        bpy.ops.import_scene.gltf(filepath=str(asset_path))
    elif suffix == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(asset_path))
    elif suffix == ".obj":
        bpy.ops.wm.obj_import(filepath=str(asset_path))
    else:
        raise ValueError(
            f"Unsupported asset format '{suffix}'. Supported: .glb, .gltf, .fbx, .obj, .blend"
        )


def main(argv: list[str]) -> int:
    if "--" not in argv:
        raise SystemExit("Usage: blender_inspector.py -- <asset_path> <profile> <output_json>")
    args = argv[argv.index("--") + 1 :]
    if len(args) != 3:
        raise SystemExit("Expected 3 arguments: <asset_path> <profile> <output_json>")

    asset_path = Path(args[0]).resolve()
    profile = args[1]
    output_json = Path(args[2]).resolve()

    load_asset_into_clean_scene(asset_path)
    report = inspect_scene_objects(
        list(bpy.context.scene.objects),
        asset_name=asset_path.stem,
        source_path=str(asset_path),
        profile=profile,
    )
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(report.to_json(), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
