"""Command-line interface for MeshGuard (`meshguard lint <asset> --profile godot_4`)."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from meshguard_core.blender_runner import run_blender_script
from meshguard_core.profiles import PROFILES, get_profile
from meshguard_core.schema import AssetMetrics, LintIssue, LintReport, Severity
from meshguard_core.scoring import format_markdown_report

_REPO_ROOT = Path(__file__).resolve().parent.parent
_INSPECTOR_SCRIPT = Path(__file__).resolve().parent / "blender_inspector.py"
_BATCH_SCRIPT = _REPO_ROOT / "meshguard_addon" / "batch.py"


def _report_from_dict(data: dict) -> LintReport:
    metrics = AssetMetrics(**data["metrics"])
    issues = [
        LintIssue(
            rule_id=item["rule_id"],
            severity=Severity(item["severity"]),
            deduction=item["deduction"],
            message=item["message"],
            auto_fixable=item.get("auto_fixable", True),
        )
        for item in data["issues"]
    ]
    return LintReport(
        schema_version=data["schema_version"],
        asset_name=data["asset_name"],
        source_path=data["source_path"],
        profile=data["profile"],
        score=data["score"],
        grade=data["grade"],
        passed=data["passed"],
        metrics=metrics,
        issues=issues,
    )


def lint_asset_file(
    asset_path: str | Path,
    *,
    profile: str = "godot_4",
    blender_bin: str | Path | None = None,
) -> LintReport:
    """Run headless Blender inspection on a 3D asset file and return a LintReport."""
    resolved = Path(asset_path).resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Asset file not found: {resolved}")
    # Validate profile early so typos fail fast before spinning up Blender.
    prof = get_profile(profile)

    with tempfile.TemporaryDirectory(prefix="meshguard_") as tmp_dir:
        out_json = Path(tmp_dir) / "report.json"
        run_blender_script(
            _INSPECTOR_SCRIPT,
            script_args=[str(resolved), prof.name, str(out_json)],
            blender_bin=blender_bin,
            extra_pythonpath=[_REPO_ROOT],
        )
        data = json.loads(out_json.read_text(encoding="utf-8"))
        return _report_from_dict(data)


def batch_fix_folder(
    input_dir: str | Path,
    output_dir: str | Path,
    *,
    profile: str = "godot_4",
    bake_textures: bool = False,
    blender_bin: str | Path | None = None,
) -> list[dict]:
    """Run headless Blender batch auto-fix across an entire folder of 3D assets."""
    in_resolved = Path(input_dir).resolve()
    out_resolved = Path(output_dir).resolve()
    if not in_resolved.is_dir():
        raise FileNotFoundError(f"Batch input directory not found: {in_resolved}")
    prof = get_profile(profile)

    with tempfile.TemporaryDirectory(prefix="meshguard_batch_") as tmp_dir:
        summary_json = Path(tmp_dir) / "batch_summary.json"
        run_blender_script(
            _BATCH_SCRIPT,
            script_args=[
                str(in_resolved),
                str(out_resolved),
                prof.name,
                str(summary_json),
                "1" if bake_textures else "0",
            ],
            blender_bin=blender_bin,
            extra_pythonpath=[_REPO_ROOT],
            timeout_seconds=600,
        )
        return json.loads(summary_json.read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="meshguard",
        description="MeshGuard — Open-Core Game-Ready 3D Asset Linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    lint_cmd = sub.add_parser("lint", help="Inspect a 3D asset and output a health report card.")
    lint_cmd.add_argument("asset", type=Path, help="Path to .glb, .gltf, .fbx, .obj, or .blend")
    lint_cmd.add_argument(
        "--profile",
        default="godot_4",
        choices=sorted(PROFILES.keys()),
        help="Target game-engine profile (default: godot_4).",
    )
    lint_cmd.add_argument(
        "--format",
        dest="output_format",
        default="markdown",
        choices=("markdown", "json"),
        help="Output format (default: markdown).",
    )
    lint_cmd.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional file path to write the report.",
    )
    lint_cmd.add_argument(
        "--blender-bin",
        type=Path,
        default=None,
        help="Optional explicit path to the Blender executable.",
    )

    batch_cmd = sub.add_parser(
        "batch",
        help="Batch auto-fix, optimize & export an entire folder of 3D assets (CSV + MD report).",
    )
    batch_cmd.add_argument("input_dir", type=Path, help="Folder containing raw 3D models.")
    batch_cmd.add_argument("output_dir", type=Path, help="Folder for game-ready exports & reports.")
    batch_cmd.add_argument(
        "--profile",
        default="godot_4",
        choices=sorted(PROFILES.keys()),
        help="Target game-engine profile (default: godot_4).",
    )
    batch_cmd.add_argument(
        "--bake",
        action="store_true",
        help="Enable high-to-low PBR texture re-baking during batch decimation.",
    )
    batch_cmd.add_argument(
        "--blender-bin",
        type=Path,
        default=None,
        help="Optional explicit path to the Blender executable.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "lint":
        report = lint_asset_file(
            args.asset,
            profile=args.profile,
            blender_bin=args.blender_bin,
        )
        rendered = (
            report.to_json()
            if args.output_format == "json"
            else format_markdown_report(report)
        )
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="" if rendered.endswith("\n") else "\n")
        return 0 if report.passed else 1

    if args.command == "batch":
        rows = batch_fix_folder(
            args.input_dir,
            args.output_dir,
            profile=args.profile,
            bake_textures=args.bake,
            blender_bin=args.blender_bin,
        )
        errors = sum(1 for r in rows if r["status"] == "ERROR")
        print(
            f"MeshGuard Batch complete: {len(rows)} asset(s) processed ({errors} error(s)). "
            f"Reports saved to {args.output_dir}"
        )
        return 0 if errors == 0 else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
