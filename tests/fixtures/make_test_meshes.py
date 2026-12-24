"""Headless Blender script that generates deterministic clean and broken .glb test fixtures.

Run via:
    blender --background --factory-startup --python-exit-code 1 \
        --python tests/fixtures/make_test_meshes.py -- <output_dir>
"""

from __future__ import annotations

import sys
from pathlib import Path

import bmesh
import bpy


def _reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _export_glb(output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(output_path),
        export_format="GLB",
        export_apply=False,
    )


def create_clean_crate(output_dir: Path) -> Path:
    """Create a clean 1m cube: bottom-center pivot, manifold, UVs, 1 material, scale (1,1,1)."""
    _reset_scene()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.5))
    obj = bpy.context.active_object
    obj.name = "CleanCrate"

    # Shift mesh vertices so object origin sits at bottom-center (0, 0, 0).
    for vert in obj.data.vertices:
        vert.co.z += 0.5
    obj.location = (0.0, 0.0, 0.0)
    obj.data.update()

    mat = bpy.data.materials.new(name="CrateMat")
    mat.use_nodes = True
    obj.data.materials.append(mat)

    out = output_dir / "clean_crate.glb"
    _export_glb(out)
    return out


def create_broken_ai_prop(output_dir: Path) -> Path:
    """Create a broken prop with holes, flipped normals, floaters, no UVs, and bad scale."""
    _reset_scene()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = "BrokenAIProp"
    mesh = obj.data

    # Remove all UV layers.
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])

    # Modify geometry with bmesh: delete 1 face (hole/non-manifold), flip 2 faces, add loose verts.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()

    # Delete first face to create an open non-manifold boundary.
    bmesh.ops.delete(bm, geom=[bm.faces[0]], context="FACES_ONLY")
    bm.faces.ensure_lookup_table()

    # Flip two remaining faces inside-out.
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:2])

    # Add floating loose vertices (not connected to any edge/face).
    bm.verts.new((3.0, 3.0, 3.0))
    bm.verts.new((3.2, 3.1, 3.0))

    # Add a tiny disconnected floating triangle speck.
    v1 = bm.verts.new((2.0, 0.0, 2.0))
    v2 = bm.verts.new((2.05, 0.0, 2.0))
    v3 = bm.verts.new((2.0, 0.05, 2.0))
    bm.faces.new((v1, v2, v3))

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    # Bad unapplied non-uniform scale & off-center location.
    obj.scale = (2.5, 0.7, 3.0)
    obj.location = (5.0, -4.0, 2.0)

    # Excessive materials (4 distinct materials assigned to faces, exceeding all engine limits).
    for idx in range(4):
        mat = bpy.data.materials.new(name=f"PropMat_{idx}")
        mat.use_nodes = True
        mesh.materials.append(mat)
    for face_idx, poly in enumerate(mesh.polygons):
        poly.material_index = face_idx % 4

    out = output_dir / "broken_ai_prop.glb"
    _export_glb(out)
    return out


def create_high_poly_blob(output_dir: Path) -> Path:
    """Create a dense ~32k-triangle sphere that exceeds standard prop triangle budgets."""
    _reset_scene()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=128, radius=1.0)
    obj = bpy.context.active_object
    obj.name = "HighPolyBlob"

    mat = bpy.data.materials.new(name="BlobMat")
    mat.use_nodes = True
    obj.data.materials.append(mat)

    out = output_dir / "high_poly_blob.glb"
    _export_glb(out)
    return out


def main(argv: list[str]) -> int:
    if "--" not in argv:
        raise SystemExit("Usage: make_test_meshes.py -- <output_dir>")
    args = argv[argv.index("--") + 1 :]
    if len(args) != 1:
        raise SystemExit("Expected exactly 1 argument: <output_dir>")

    output_dir = Path(args[0]).resolve()
    outputs = [
        create_clean_crate(output_dir),
        create_broken_ai_prop(output_dir),
        create_high_poly_blob(output_dir),
    ]
    for path in outputs:
        print(f"GENERATED: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
