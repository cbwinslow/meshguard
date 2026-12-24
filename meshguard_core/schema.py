"""Data contracts and JSON v1.0 schema for MeshGuard lint reports."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any

SCHEMA_VERSION = "1.0"


class Severity(str, Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"


def grade_for_score(score: int) -> str:
    """Convert a 0-100 health score into an A-F letter grade."""
    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got {score}")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 50:
        return "D"
    return "F"


@dataclass(frozen=True)
class EngineProfile:
    """Game-engine budget and export contract."""

    name: str
    max_triangles: int
    max_materials: int
    default_export_format: str  # "glb" or "fbx"
    collider_pattern: str
    lod_pattern: str
    require_lods: bool = False
    require_collider: bool = False
    min_pass_score: int = 80


@dataclass(frozen=True)
class AssetMetrics:
    """Measured geometric and structural properties of a 3D asset."""

    triangles: int
    vertices: int
    non_manifold_edges: int
    inverted_faces: int
    loose_vertices: int
    loose_islands: int
    degenerate_faces: int
    material_count: int
    has_uv_map: bool
    has_lods: bool
    has_collider: bool
    unapplied_transform: bool = False
    pivot_outside_bounds: bool = False
    empty_material_slots: int = 0


@dataclass(frozen=True)
class LintIssue:
    """A single failing rule reported by the MeshGuard linter."""

    rule_id: str
    severity: Severity
    deduction: int
    message: str
    auto_fixable: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "deduction": self.deduction,
            "message": self.message,
            "auto_fixable": self.auto_fixable,
        }


@dataclass(frozen=True)
class LintReport:
    """Complete deterministic lint report matching JSON schema v1.0."""

    asset_name: str
    source_path: str
    profile: str
    score: int
    grade: str
    passed: bool
    metrics: AssetMetrics
    issues: list[LintIssue] = field(default_factory=list)
    schema_version: str = SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "asset_name": self.asset_name,
            "source_path": self.source_path,
            "profile": self.profile,
            "score": self.score,
            "grade": self.grade,
            "passed": self.passed,
            "metrics": asdict(self.metrics),
            "issues": [issue.to_dict() for issue in self.issues],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)
