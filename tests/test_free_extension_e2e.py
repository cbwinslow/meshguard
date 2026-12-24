"""Clean-room E2E test for the MeshGuard Free Blender Extension .zip."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from meshguard_core.blender_runner import run_blender_script
from scripts.build_free_extension import build_free_extension_zip


def test_free_extension_zip_install_and_inspect(
    synthetic_meshes: dict[str, Path],
    tmp_path: Path,
    blender_bin: Path,
) -> None:
    """Verify MeshGuard Free .zip has blender_manifest.toml and grades meshes in clean Blender."""
    zip_path = build_free_extension_zip(tmp_path / "meshguard_free-0.1.0.zip")
    assert zip_path.is_file()

    addons_dir = tmp_path / "free_addons"
    addons_dir.mkdir()
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert "meshguard_free/blender_manifest.toml" in names
        assert "meshguard_free/LICENSE" in names
        manifest = zf.read("meshguard_free/blender_manifest.toml").decode("utf-8")
        for line in manifest.splitlines():
            if line.startswith("tagline = "):
                tagline = line.split("=", 1)[1].strip().strip('"')
                assert len(tagline) <= 64, (
                    f"Blender requires tagline <= 64 chars, got {len(tagline)}"
                )
        zf.extractall(addons_dir)

    out_json = tmp_path / "free_result.json"
    driver = tmp_path / "drive_free.py"
    driver.write_text(
        f"""
import json
import sys
from pathlib import Path
import bpy

sys.path.insert(0, {str(addons_dir)!r})
import meshguard_free

meshguard_free.register()
assert hasattr(bpy.types, "MESHGUARD_FREE_PT_panel")
assert bpy.ops.meshguard_free.pro_upgrade() == {{"FINISHED"}}
assert meshguard_free.PRO_UPGRADE_URL.startswith("https://")
assert len(meshguard_free.PRO_HIGHLIGHTS) >= 5

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath={str(synthetic_meshes["broken_ai_prop"])!r})
bpy.context.scene.meshguard_free.profile = "godot_4"
assert bpy.ops.meshguard_free.inspect() == {{"FINISHED"}}
broken_score = bpy.context.scene.meshguard_free.last_score
broken_grade = bpy.context.scene.meshguard_free.last_grade

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath={str(synthetic_meshes["clean_crate"])!r})
bpy.context.scene.meshguard_free.profile = "godot_4"
assert bpy.ops.meshguard_free.inspect() == {{"FINISHED"}}
clean_score = bpy.context.scene.meshguard_free.last_score
clean_grade = bpy.context.scene.meshguard_free.last_grade

meshguard_free.unregister()

Path({str(out_json)!r}).write_text(
    json.dumps({{
        "broken": {{"score": broken_score, "grade": broken_grade}},
        "clean": {{"score": clean_score, "grade": clean_grade}},
    }}),
    encoding="utf-8",
)
""",
        encoding="utf-8",
    )

    run_blender_script(driver, blender_bin=blender_bin)
    result = json.loads(out_json.read_text(encoding="utf-8"))
    assert result["broken"]["grade"] == "F"
    assert result["broken"]["score"] < 50
    assert result["clean"]["grade"] == "A"
    assert result["clean"]["score"] >= 95
