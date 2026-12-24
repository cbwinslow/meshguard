"""Pure-Python contract tests for MeshGuard schema, grading, and engine profiles."""

from __future__ import annotations

import json

import pytest

from meshguard_core import (
    PROFILES,
    SCHEMA_VERSION,
    AssetMetrics,
    LintIssue,
    LintReport,
    Severity,
    get_profile,
    grade_for_score,
)


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (100, "A"),
        (90, "A"),
        (89, "B"),
        (80, "B"),
        (79, "C"),
        (70, "C"),
        (69, "D"),
        (50, "D"),
        (49, "F"),
        (0, "F"),
    ],
)
def test_grade_for_score_boundaries(score: int, expected: str) -> None:
    assert grade_for_score(score) == expected


def test_grade_for_score_rejects_out_of_range() -> None:
    with pytest.raises(ValueError):
        grade_for_score(-1)
    with pytest.raises(ValueError):
        grade_for_score(101)


def test_builtin_profiles_exist_and_fail_fast() -> None:
    assert set(PROFILES.keys()) == {"unreal_5", "unity", "godot_4", "mobile"}
    assert get_profile("Godot_4").default_export_format == "glb"
    assert get_profile("unreal_5").collider_pattern.startswith("UCX_")
    with pytest.raises(ValueError, match="Unknown engine profile"):
        get_profile("cryengine_99")


def test_lint_report_json_v1_contract() -> None:
    metrics = AssetMetrics(
        triangles=1200,
        vertices=650,
        non_manifold_edges=0,
        inverted_faces=0,
        loose_vertices=0,
        loose_islands=1,
        degenerate_faces=0,
        material_count=1,
        has_uv_map=True,
        has_lods=False,
        has_collider=False,
    )
    issue = LintIssue(
        rule_id="ENGINE_EXTRAS",
        severity=Severity.WARNING,
        deduction=5,
        message="No LODs or collider found.",
    )
    report = LintReport(
        asset_name="clean_crate",
        source_path="clean_crate.glb",
        profile="godot_4",
        score=95,
        grade="A",
        passed=True,
        metrics=metrics,
        issues=[issue],
    )
    payload = json.loads(report.to_json())
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["score"] == 95
    assert payload["grade"] == "A"
    assert payload["passed"] is True
    assert payload["metrics"]["triangles"] == 1200
    assert payload["issues"][0]["rule_id"] == "ENGINE_EXTRAS"
    assert payload["issues"][0]["severity"] == "WARNING"
