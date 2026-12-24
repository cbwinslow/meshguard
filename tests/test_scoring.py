"""Pure-Python unit tests for all 10 MeshGuard scoring rules and Markdown formatting."""

from __future__ import annotations

from meshguard_core import AssetMetrics, evaluate_metrics, format_markdown_report


def _perfect_metrics() -> AssetMetrics:
    return AssetMetrics(
        triangles=1_200,
        vertices=650,
        non_manifold_edges=0,
        inverted_faces=0,
        loose_vertices=0,
        loose_islands=1,
        degenerate_faces=0,
        material_count=1,
        has_uv_map=True,
        has_lods=True,
        has_collider=True,
        unapplied_transform=False,
        pivot_outside_bounds=False,
        empty_material_slots=0,
    )


def test_perfect_asset_scores_100_grade_a() -> None:
    report = evaluate_metrics(
        asset_name="perfect_crate",
        source_path="perfect_crate.glb",
        metrics=_perfect_metrics(),
        profile="godot_4",
    )
    assert report.score == 100
    assert report.grade == "A"
    assert report.passed is True
    assert report.issues == []


def test_all_10_rules_trigger_and_score_hits_zero() -> None:
    worst = AssetMetrics(
        triangles=200_000,
        vertices=110_000,
        non_manifold_edges=42,
        inverted_faces=18,
        loose_vertices=9,
        loose_islands=4,
        degenerate_faces=7,
        material_count=5,
        has_uv_map=False,
        has_lods=False,
        has_collider=False,
        unapplied_transform=True,
        pivot_outside_bounds=True,
        empty_material_slots=2,
    )
    report = evaluate_metrics(
        asset_name="disaster_mesh",
        source_path="disaster_mesh.glb",
        metrics=worst,
        profile="godot_4",
    )
    rule_ids = {issue.rule_id for issue in report.issues}
    assert rule_ids == {
        "MESH_TRI_BUDGET",
        "MESH_NON_MANIFOLD",
        "MESH_INVERTED_NORMALS",
        "MESH_LOOSE_GEOMETRY",
        "MESH_DEGENERATE_FACES",
        "TRANSFORM_UNAPPLIED",
        "TRANSFORM_PIVOT",
        "UV_MISSING_OR_OVERLAP",
        "MATERIAL_SLOTS",
        "ENGINE_EXTRAS",
    }
    assert report.score == 0
    assert report.grade == "F"
    assert report.passed is False


def test_markdown_report_contains_key_sections() -> None:
    report = evaluate_metrics(
        asset_name="test_crate",
        source_path="test_crate.glb",
        metrics=_perfect_metrics(),
        profile="unreal_5",
    )
    md = format_markdown_report(report)
    assert "# MeshGuard Report Card — `test_crate`" in md
    assert "**100/100 (Grade A)**" in md
    assert "**PASS**" in md
    assert "Asset is 100% game-ready." in md
