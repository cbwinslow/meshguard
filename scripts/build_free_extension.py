"""Build the MIT open-source MeshGuard Free Blender Extension (.zip + blender_manifest.toml).

Ready for submission to Blender's official Extensions Platform (extensions.blender.org)
and direct installation in Blender 4.0+.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_SRC = REPO_ROOT / "meshguard_core"
DIST_DIR = REPO_ROOT / "dist"
MODULE_NAME = "meshguard_free"
VERSION = "0.2.0"

BLENDER_MANIFEST_TOML = f"""schema_version = "1.0.0"
id = "{MODULE_NAME}"
version = "{VERSION}"
name = "MeshGuard Free — Game-Ready Asset Linter"
tagline = "10-rule 0-100 game-ready linter for Unreal, Unity & Godot"
maintainer = "Blaine Winslow (CloudCurio) <blaine.winslow@gmail.com>"
type = "add-on"
website = "https://github.com/cbwinslow/meshguard"
tags = ["Import-Export", "Mesh"]
blender_version_min = "4.0.0"
license = ["SPDX:MIT"]
"""

FREE_INIT_PY = '''"""MeshGuard Free — Open-Source 10-Rule Game-Ready Linter for Blender 4.0+."""

from __future__ import annotations

import sys
from pathlib import Path

_ADDON_DIR = str(Path(__file__).resolve().parent)
if _ADDON_DIR not in sys.path:
    sys.path.insert(0, _ADDON_DIR)

import bpy  # noqa: E402
from bpy.props import (  # noqa: E402
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)

from meshguard_core.blender_inspector import (  # noqa: E402
    _is_backup_object,
    _is_collider_helper,
    _is_lod_helper,
    inspect_scene_objects,
)

bl_info = {
    "name": "MeshGuard Free — Game-Ready Asset Linter",
    "author": "Blaine Winslow (CloudCurio)",
    "version": (0, 2, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > MeshGuard",
    "description": "Free MIT 10-rule 0-100 game-readiness linter for Unreal, Unity & Godot.",
    "doc_url": "https://github.com/cbwinslow/meshguard",
    "tracker_url": "https://github.com/cbwinslow/meshguard/issues",
    "category": "Import-Export",
}

PROFILE_ITEMS = [
    ("godot_4", "Godot 4 (.glb)", "15k tris, 2 materials, -colonly collider"),
    ("unreal_5", "Unreal Engine 5 (.fbx)", "25k tris, 3 materials, UCX_ collider"),
    ("unity", "Unity (.fbx)", "15k tris, 2 materials, _Collider"),
    ("mobile", "Mobile / Quest (.glb)", "3.5k tris, 1 material, _Collider"),
]

PRO_UPGRADE_URL = "https://cbwinslow.github.io/meshguard/#pricing"

PRO_HIGHLIGHTS = (
    (
        "1-Click Non-Destructive Auto-Fix + Restore Original",
        "Repairs holes, inverted normals, loose specks, transforms & pivots while keeping an "
        "untouched backup you can revert to in 1 click.",
    ),
    (
        "GPU-Accelerated PBR Baking + 1-Click ORM Packing",
        "Auto-detects OptiX/CUDA/HIP/Metal with self-healing CPU fallback (no black bakes!) "
        "and packs Occlusion/Roughness/Metallic into 1 UE5/Godot texture (3x less VRAM).",
    ),
    (
        "4 Engine Collider Shapes + Auto LOD1/LOD2 Chains",
        "Generate Convex (UCX_), Box (UBX_), Sphere (USP_), or Capsule (UCP_) wireframe "
        "colliders plus hidden LOD1/LOD2 meshes for Unreal 5, Unity, Godot 4 & Mobile.",
    ),
    (
        "Rigged Character Protection & Fast Clean Exports",
        "Protects Armature skeletons & vertex weights (unlike black-box AI fixers), purges "
        "bloated unused Actions (faster than Better FBX), and cleans .001 names.",
    ),
    (
        "1,000,000+ Poly & 5,000-Object Scale + Batch Folder CLI",
        "Stress-tested on 1,054,152-triangle meshes and 5,000-object scenes. Includes "
        "Batch Folder Auto-Fix CLI with CSV + Markdown QA reports.",
    ),
)


class MeshGuardFreeIssueItem(bpy.types.PropertyGroup):
    rule_id: StringProperty(name="Rule ID")
    severity: StringProperty(name="Severity")
    deduction: IntProperty(name="Deduction")
    message: StringProperty(name="Message")


class MeshGuardFreeSettings(bpy.types.PropertyGroup):
    profile: EnumProperty(name="Target Engine", items=PROFILE_ITEMS, default="godot_4")
    has_report: BoolProperty(default=False)
    last_score: IntProperty(default=0)
    last_grade: StringProperty(default="")
    last_passed: BoolProperty(default=False)
    last_triangles: IntProperty(default=0)
    issues: CollectionProperty(type=MeshGuardFreeIssueItem)


class MESHGUARD_FREE_OT_inspect(bpy.types.Operator):
    """Run the free 10-rule MeshGuard game-readiness audit on the current scene."""

    bl_idname = "meshguard_free.inspect"
    bl_label = "Inspect Scene (Free)"
    bl_description = "Audit your 3D model against 10 game-engine readiness rules"
    bl_options = {"REGISTER"}

    def execute(self, context: bpy.types.Context) -> set[str]:
        scene = context.scene
        mg = scene.meshguard_free
        asset_name = Path(bpy.data.filepath).stem if bpy.data.filepath else "SceneAsset"
        for obj in scene.objects:
            if (
                obj.type == "MESH"
                and not _is_backup_object(obj)
                and not _is_lod_helper(obj.name)
                and not _is_collider_helper(obj.name)
            ):
                asset_name = obj.name
                break

        try:
            report = inspect_scene_objects(
                list(scene.objects),
                asset_name=asset_name,
                source_path=bpy.data.filepath or "<unsaved scene>",
                profile=mg.profile,
            )
        except Exception as exc:
            self.report({"ERROR"}, f"MeshGuard Inspect failed: {exc}")
            return {"CANCELLED"}

        mg.has_report = True
        mg.last_score = report.score
        mg.last_grade = report.grade
        mg.last_passed = report.passed
        mg.last_triangles = report.metrics.triangles
        mg.issues.clear()
        for issue in report.issues:
            item = mg.issues.add()
            item.rule_id = issue.rule_id
            item.severity = issue.severity.value
            item.deduction = issue.deduction
            item.message = issue.message

        status = "PASS" if report.passed else "FAIL"
        self.report({"INFO"}, f"MeshGuard: {report.score}/100 (Grade {report.grade} - {status})")
        return {"FINISHED"}


class MESHGUARD_FREE_OT_pro_upgrade(bpy.types.Operator):
    """Show all MeshGuard Pro features, competitor advantages, and direct upgrade link."""

    bl_idname = "meshguard_free.pro_upgrade"
    bl_label = "Unlock MeshGuard Pro"
    bl_description = (
        "See what MeshGuard Pro unlocks: 1-Click Auto-Fix, GPU/ORM PBR Baking, "
        "4 Collider Shapes, LODs, Rig Protection & Batch CLI (replaces 4-5 paid add-ons)"
    )
    bl_options = {"REGISTER"}

    def invoke(self, context: bpy.types.Context, event: bpy.types.Event) -> set[str]:
        return context.window_manager.invoke_props_dialog(self, width=540)

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout

        hero = layout.box()
        hero.label(
            text="Stop Fixing 3D Models By Hand — Upgrade to MeshGuard Pro",
            icon="SOLO_ON",
        )
        hero.label(
            text="Replaces 4-5 separate $20-$45 add-ons (Cleanup, Baking, ORM, Colliders, Export)"
        )
        hero.label(
            text="in ONE clean offline panel — One-Time Purchase, Zero Subscriptions, Zero Credits!"
        )

        for title, desc in PRO_HIGHLIGHTS:
            box = layout.box()
            box.label(text=title, icon="CHECKMARK")
            words = desc.split()
            line = ""
            for w in words:
                if len(line) + len(w) + 1 <= 76:
                    line = f"{line} {w}".strip()
                else:
                    box.label(text=line)
                    line = w
            if line:
                box.label(text=line)

        cta = layout.box()
        cta.label(
            text="Indie ($29) & Studio ($59) — 100% Offline Pure Python for Win / Mac / Linux",
            icon="FUND",
        )
        row = cta.row()
        row.scale_y = 1.4
        op = row.operator(
            "wm.url_open",
            text="Get MeshGuard Pro Now (Open Store Page)",
            icon="URL",
        )
        op.url = PRO_UPGRADE_URL

    def execute(self, context: bpy.types.Context) -> set[str]:
        self.report(
            {"INFO"},
            "Upgrade to MeshGuard Pro (Auto-Fix, GPU/ORM Bake & Export): "
            f"{PRO_UPGRADE_URL}",
        )
        return {"FINISHED"}


class MESHGUARD_FREE_PT_panel(bpy.types.Panel):
    bl_label = "MeshGuard Free"
    bl_idname = "MESHGUARD_FREE_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MeshGuard"

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        mg = context.scene.meshguard_free

        box = layout.box()
        box.label(text="Target Game Engine", icon="WORLD")
        box.prop(mg, "profile", text="")

        row = layout.row()
        row.scale_y = 1.3
        row.operator("meshguard_free.inspect", icon="VIEWZOOM")

        if mg.has_report:
            report_box = layout.box()
            icon = "CHECKMARK" if mg.last_passed else "ERROR"
            status = "PASS" if mg.last_passed else "FAIL"
            report_box.label(
                text=f"Score: {mg.last_score}/100 (Grade {mg.last_grade}) — {status}",
                icon=icon,
            )
            report_box.label(text=f"Triangles: {mg.last_triangles:,}", icon="MESH_DATA")
            if len(mg.issues) == 0:
                report_box.label(text="All 10 checks passed!", icon="FUND")
            else:
                col = report_box.column(align=True)
                for item in mg.issues:
                    sev_icon = "CANCEL" if item.severity == "ERROR" else "INFO"
                    col.label(
                        text=f"[{item.severity}] {item.rule_id} (-{item.deduction})",
                        icon=sev_icon,
                    )
                    if item.message:
                        col.label(text=f"  {item.message[:46]}")
                fix_row = report_box.row()
                fix_row.operator(
                    "meshguard_free.pro_upgrade",
                    text=f"Fix All {len(mg.issues)} Issue(s) in 1 Click (Pro)",
                    icon="MODIFIER",
                )

        help_row = layout.row()
        help_op = help_row.operator("wm.url_open", text="User Guide & Docs", icon="HELP")
        help_op.url = "https://github.com/cbwinslow/meshguard/blob/main/docs/USER_GUIDE.md"

        pro_box = layout.box()
        pro_box.label(text="Upgrade to MeshGuard Pro", icon="SOLO_ON")
        pro_box.label(text="1-Click Auto-Fix • GPU/ORM Bake • LODs")
        pro_box.label(text="4 Collider Shapes • Rig Protection • Batch")
        pro_box.operator(
            "meshguard_free.pro_upgrade",
            text="Compare Free vs. Pro Features",
            icon="INFO",
        )
        buy_row = pro_box.row()
        buy_row.scale_y = 1.2
        op = buy_row.operator("wm.url_open", text="Get MeshGuard Pro ($29)", icon="URL")
        op.url = PRO_UPGRADE_URL


_CLASSES = (
    MeshGuardFreeIssueItem,
    MeshGuardFreeSettings,
    MESHGUARD_FREE_OT_inspect,
    MESHGUARD_FREE_OT_pro_upgrade,
    MESHGUARD_FREE_PT_panel,
)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.meshguard_free = PointerProperty(type=MeshGuardFreeSettings)


def unregister() -> None:
    if hasattr(bpy.types.Scene, "meshguard_free"):
        del bpy.types.Scene.meshguard_free
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
'''


def _iter_python_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*.py") if "__pycache__" not in p.parts and p.is_file()
    )


def build_free_extension_zip(output_path: Path | None = None) -> Path:
    """Build the self-contained MIT MeshGuard Free extension .zip."""
    if output_path is None:
        DIST_DIR.mkdir(parents=True, exist_ok=True)
        output_path = DIST_DIR / f"{MODULE_NAME}-{VERSION}.zip"
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{MODULE_NAME}/blender_manifest.toml", BLENDER_MANIFEST_TOML)
        zf.writestr(f"{MODULE_NAME}/__init__.py", FREE_INIT_PY)
        license_path = REPO_ROOT / "LICENSE"
        if license_path.is_file():
            zf.write(license_path, arcname=f"{MODULE_NAME}/LICENSE")
        for py_file in _iter_python_files(CORE_SRC):
            rel = py_file.relative_to(CORE_SRC)
            zf.write(py_file, arcname=f"{MODULE_NAME}/meshguard_core/{rel.as_posix()}")

    return output_path


if __name__ == "__main__":
    zip_path = build_free_extension_zip()
    print(f"BUILT_FREE_ZIP: {zip_path} ({zip_path.stat().st_size:,} bytes)")
