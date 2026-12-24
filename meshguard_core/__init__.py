"""MeshGuard open-source core: game-ready 3D asset linting, scoring, and engine contracts."""

from meshguard_core.cli import lint_asset_file
from meshguard_core.profiles import PROFILES, get_profile
from meshguard_core.schema import (
    SCHEMA_VERSION,
    AssetMetrics,
    EngineProfile,
    LintIssue,
    LintReport,
    Severity,
    grade_for_score,
)
from meshguard_core.scoring import evaluate_metrics, format_markdown_report

__version__ = "0.1.0"

__all__ = [
    "AssetMetrics",
    "EngineProfile",
    "LintIssue",
    "LintReport",
    "PROFILES",
    "SCHEMA_VERSION",
    "Severity",
    "__version__",
    "evaluate_metrics",
    "format_markdown_report",
    "get_profile",
    "grade_for_score",
    "lint_asset_file",
]
