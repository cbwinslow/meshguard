"""Pure-Python 10-rule game-readiness scoring rubric and Markdown report formatter."""

from __future__ import annotations

from meshguard_core.profiles import get_profile
from meshguard_core.schema import (
    AssetMetrics,
    EngineProfile,
    LintIssue,
    LintReport,
    Severity,
    grade_for_score,
)


def evaluate_metrics(
    *,
    asset_name: str,
    source_path: str,
    metrics: AssetMetrics,
    profile: str | EngineProfile = "godot_4",
) -> LintReport:
    """Evaluate AssetMetrics against all 10 MeshGuard rules and return a LintReport."""
    prof = get_profile(profile) if isinstance(profile, str) else profile
    issues: list[LintIssue] = []

    # Rule 1: Triangle budget (-20, ERROR)
    if metrics.triangles > prof.max_triangles:
        issues.append(
            LintIssue(
                rule_id="MESH_TRI_BUDGET",
                severity=Severity.ERROR,
                deduction=20,
                message=(
                    f"Mesh has {metrics.triangles:,} triangles "
                    f"(limit for {prof.name} is {prof.max_triangles:,})."
                ),
            )
        )

    # Rule 2: Non-manifold edges (-15, ERROR)
    if metrics.non_manifold_edges > 0:
        issues.append(
            LintIssue(
                rule_id="MESH_NON_MANIFOLD",
                severity=Severity.ERROR,
                deduction=15,
                message=(
                    f"Found {metrics.non_manifold_edges:,} non-manifold edge(s) "
                    "(holes, open boundaries, or broken seams)."
                ),
            )
        )

    # Rule 3: Inverted normals (-15, ERROR)
    if metrics.inverted_faces > 0:
        issues.append(
            LintIssue(
                rule_id="MESH_INVERTED_NORMALS",
                severity=Severity.ERROR,
                deduction=15,
                message=(
                    f"Found {metrics.inverted_faces:,} face(s) with inverted normals "
                    "(will render inside-out or invisible in game engines)."
                ),
            )
        )

    # Rule 4: Loose geometry (-10, WARNING)
    if metrics.loose_vertices > 0 or metrics.loose_islands > 1:
        issues.append(
            LintIssue(
                rule_id="MESH_LOOSE_GEOMETRY",
                severity=Severity.WARNING,
                deduction=10,
                message=(
                    f"Found {metrics.loose_vertices:,} loose vertex/vertices and "
                    f"{metrics.loose_islands:,} disconnected mesh island(s)."
                ),
            )
        )

    # Rule 5: Degenerate faces (-5, WARNING)
    if metrics.degenerate_faces > 0:
        issues.append(
            LintIssue(
                rule_id="MESH_DEGENERATE_FACES",
                severity=Severity.WARNING,
                deduction=5,
                message=(
                    f"Found {metrics.degenerate_faces:,} zero-area degenerate face(s) "
                    "that can cause shading or bake glitches."
                ),
            )
        )

    # Rule 6: Unapplied transforms (-10, ERROR)
    if metrics.unapplied_transform:
        issues.append(
            LintIssue(
                rule_id="TRANSFORM_UNAPPLIED",
                severity=Severity.ERROR,
                deduction=10,
                message=(
                    "Object has unapplied scale or rotation "
                    "(models may import sideways or at the wrong size)."
                ),
            )
        )

    # Rule 7: Pivot / origin offset (-5, WARNING)
    if metrics.pivot_outside_bounds:
        issues.append(
            LintIssue(
                rule_id="TRANSFORM_PIVOT",
                severity=Severity.WARNING,
                deduction=5,
                message="Object pivot/origin is offset away from the mesh base or world origin.",
            )
        )

    # Rule 8: Missing UV map (-10, ERROR)
    if not metrics.has_uv_map:
        issues.append(
            LintIssue(
                rule_id="UV_MISSING_OR_OVERLAP",
                severity=Severity.ERROR,
                deduction=10,
                message="Mesh has no UV map (textures cannot be displayed or baked).",
            )
        )

    # Rule 9: Material slots (-5, WARNING)
    if metrics.material_count > prof.max_materials or metrics.empty_material_slots > 0:
        parts: list[str] = []
        if metrics.material_count > prof.max_materials:
            parts.append(
                f"{metrics.material_count} materials exceed {prof.name} limit of "
                f"{prof.max_materials}"
            )
        if metrics.empty_material_slots > 0:
            parts.append(f"{metrics.empty_material_slots} empty material slot(s)")
        issues.append(
            LintIssue(
                rule_id="MATERIAL_SLOTS",
                severity=Severity.WARNING,
                deduction=5,
                message="Material issue: " + "; ".join(parts) + ".",
            )
        )

    # Rule 10: Engine extras (LODs & Colliders) (-5, WARNING or ERROR if profile requires)
    missing_extras: list[str] = []
    if not metrics.has_lods:
        missing_extras.append("LODs")
    if not metrics.has_collider:
        missing_extras.append("collision mesh")
    if missing_extras:
        required_missing = (prof.require_lods and not metrics.has_lods) or (
            prof.require_collider and not metrics.has_collider
        )
        issues.append(
            LintIssue(
                rule_id="ENGINE_EXTRAS",
                severity=Severity.ERROR if required_missing else Severity.WARNING,
                deduction=5,
                message=f"Missing game-engine extras: {', '.join(missing_extras)}.",
            )
        )

    total_deduction = sum(issue.deduction for issue in issues)
    score = max(0, min(100, 100 - total_deduction))
    grade = grade_for_score(score)
    has_errors = any(issue.severity == Severity.ERROR for issue in issues)
    passed = (score >= prof.min_pass_score) and not has_errors

    return LintReport(
        asset_name=asset_name,
        source_path=source_path,
        profile=prof.name,
        score=score,
        grade=grade,
        passed=passed,
        metrics=metrics,
        issues=issues,
    )


def format_markdown_report(report: LintReport) -> str:
    """Format a LintReport as a clean, plain-English Markdown report card."""
    status = "PASS" if report.passed else "FAIL"
    lines = [
        f"# MeshGuard Report Card — `{report.asset_name}`",
        "",
        f"- **Status:** **{status}**",
        f"- **Health Score:** **{report.score}/100 (Grade {report.grade})**",
        f"- **Target Engine Profile:** `{report.profile}`",
        f"- **Source:** `{report.source_path}`",
        "",
        "## Metrics Summary",
        f"- Triangles: `{report.metrics.triangles:,}` | Vertices: `{report.metrics.vertices:,}`",
        f"- Non-Manifold Edges: `{report.metrics.non_manifold_edges:,}` | "
        f"Inverted Faces: `{report.metrics.inverted_faces:,}`",
        f"- Loose Vertices: `{report.metrics.loose_vertices:,}` | "
        f"Mesh Islands: `{report.metrics.loose_islands:,}` | "
        f"Degenerate Faces: `{report.metrics.degenerate_faces:,}`",
        f"- Materials: `{report.metrics.material_count}` | "
        f"UV Map: `{'Yes' if report.metrics.has_uv_map else 'No'}` | "
        f"LODs: `{'Yes' if report.metrics.has_lods else 'No'}` | "
        f"Collider: `{'Yes' if report.metrics.has_collider else 'No'}`",
        "",
        "## Issues Found",
    ]
    if not report.issues:
        lines.append("- None! Asset is 100% game-ready.")
    else:
        for issue in report.issues:
            lines.append(
                f"- **[{issue.severity.value}] `{issue.rule_id}` (-{issue.deduction} pts):** "
                f"{issue.message}"
            )
    return "\n".join(lines) + "\n"
