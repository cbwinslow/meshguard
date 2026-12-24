"""End-to-end headless Blender tests for the MeshGuard 10-rule linter and CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from meshguard_core.cli import lint_asset_file
from meshguard_core.cli import main as cli_main


def test_lint_clean_crate_passes_with_grade_a(
    synthetic_meshes: dict[str, Path],
    blender_bin: Path,
) -> None:
    report = lint_asset_file(
        synthetic_meshes["clean_crate"],
        profile="godot_4",
        blender_bin=blender_bin,
    )
    assert report.passed is True
    assert report.grade == "A"
    assert report.score >= 95
    assert report.metrics.triangles == 12
    assert report.metrics.non_manifold_edges == 0
    assert report.metrics.inverted_faces == 0
    assert report.metrics.has_uv_map is True
    assert report.metrics.unapplied_transform is False


def test_lint_broken_ai_prop_fails_and_catches_all_defects(
    synthetic_meshes: dict[str, Path],
    blender_bin: Path,
) -> None:
    report = lint_asset_file(
        synthetic_meshes["broken_ai_prop"],
        profile="godot_4",
        blender_bin=blender_bin,
    )
    rule_ids = {issue.rule_id for issue in report.issues}
    assert report.passed is False
    assert report.grade == "F"
    assert report.score < 50
    assert "MESH_NON_MANIFOLD" in rule_ids
    assert "MESH_INVERTED_NORMALS" in rule_ids
    assert "MESH_LOOSE_GEOMETRY" in rule_ids
    assert "TRANSFORM_UNAPPLIED" in rule_ids
    assert "TRANSFORM_PIVOT" in rule_ids
    assert "UV_MISSING_OR_OVERLAP" in rule_ids
    assert "MATERIAL_SLOTS" in rule_ids


def test_lint_high_poly_blob_fails_tri_budget(
    synthetic_meshes: dict[str, Path],
    blender_bin: Path,
) -> None:
    report = lint_asset_file(
        synthetic_meshes["high_poly_blob"],
        profile="godot_4",
        blender_bin=blender_bin,
    )
    rule_ids = {issue.rule_id for issue in report.issues}
    assert report.passed is False
    assert "MESH_TRI_BUDGET" in rule_ids
    assert report.metrics.triangles > 30_000


def test_cli_exit_codes_and_json_output(
    synthetic_meshes: dict[str, Path],
    tmp_path: Path,
    blender_bin: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    out_file = tmp_path / "broken_report.json"
    exit_broken = cli_main(
        [
            "lint",
            str(synthetic_meshes["broken_ai_prop"]),
            "--profile",
            "godot_4",
            "--format",
            "json",
            "--output",
            str(out_file),
            "--blender-bin",
            str(blender_bin),
        ]
    )
    assert exit_broken == 1
    payload = json.loads(out_file.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "1.0"
    assert payload["passed"] is False

    exit_clean = cli_main(
        [
            "lint",
            str(synthetic_meshes["clean_crate"]),
            "--profile",
            "godot_4",
            "--format",
            "markdown",
            "--blender-bin",
            str(blender_bin),
        ]
    )
    assert exit_clean == 0
    stdout = capsys.readouterr().out
    assert "MeshGuard Report Card" in stdout
    assert "**PASS**" in stdout
