"""Local structured logging and pre-flight guardrails for MeshGuard (100% offline)."""

from __future__ import annotations

import logging
import re
import tempfile
from pathlib import Path

_LOGGER_NAME = "meshguard"
_ILLEGAL_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
_WINDOWS_RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


def sanitize_filename(name: str, fallback: str = "MeshGuardAsset") -> str:
    """Sanitize an asset/object name so exported paths are 100% portable on Win/Mac/Linux."""
    cleaned = _ILLEGAL_FILENAME_CHARS.sub("_", name.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip(" ._")
    if not cleaned or cleaned.upper() in _WINDOWS_RESERVED_NAMES:
        return fallback
    return cleaned[:120]


def get_log_file_path() -> Path:
    """Return the default local log path (never leaves the user's machine)."""
    return Path(tempfile.gettempdir()) / "meshguard_last_run.log"


def get_logger(log_path: Path | None = None) -> logging.Logger:
    """Return a configured local file logger for MeshGuard operations."""
    logger = logging.getLogger(_LOGGER_NAME)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    target = log_path or get_log_file_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(target, mode="a", encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    except OSError:
        # Fall back to NullHandler if temp dir is somehow read-only.
        logger.addHandler(logging.NullHandler())
    return logger


def format_user_error(exc: Exception, action: str = "Operation") -> str:
    """Turn a raw Python/Blender exception into a clear, actionable plain-English error message."""
    raw = str(exc).strip() or exc.__class__.__name__
    lower = raw.lower()

    if isinstance(exc, PermissionError) or "permission denied" in lower or "read-only" in lower:
        return (
            f"{action} could not write files (permission denied). "
            "Pick a writable Export Folder (such as your Desktop or Documents) and try again."
        )
    if isinstance(exc, FileNotFoundError) or "not found" in lower:
        return f"{action} could not find the required file or folder: {raw}"
    if isinstance(exc, OSError) and ("not a directory" in lower or "file exists" in lower):
        return (
            f"{action} failed because the Export Folder path points to a file instead of a folder. "
            "Choose a valid folder path."
        )
    if "no mesh objects" in lower or "no primary mesh" in lower or "no exportable mesh" in lower:
        return (
            f"{action} found no 3D mesh to process. "
            "Import a .glb/.fbx/.obj model or select a mesh object in the 3D Viewport."
        )
    if "lod2 ratio" in lower or "lod1 ratio" in lower:
        return (
            f"{action} stopped: {raw} "
            "Tip: Keep LOD2 Ratio smaller than LOD1 Ratio (e.g., LOD1 = 0.50, LOD2 = 0.25)."
        )
    if "triangle budget" in lower:
        return f"{action} stopped: {raw} Tip: Set Max Triangles between 100 and 500,000."
    if "missing uv map" in lower:
        return (
            f"{action} cannot bake textures without a UV map. "
            "Run 1-Click Auto-Fix first to auto-generate a clean UV map."
        )
    return f"{action} failed: {raw} (Full details saved to {get_log_file_path().name})"


def validate_repair_parameters(
    *,
    max_triangles: int,
    lod1_ratio: float,
    lod2_ratio: float,
    bake_resolution: int,
) -> None:
    """Fail fast on invalid user-supplied tuning parameters before modifying any mesh."""
    if max_triangles < 100 or max_triangles > 500_000:
        raise ValueError(
            f"Triangle budget must be between 100 and 500,000 (got {max_triangles})."
        )
    if not (0.05 <= lod1_ratio <= 0.95):
        raise ValueError(f"LOD1 ratio must be between 0.05 and 0.95 (got {lod1_ratio}).")
    if not (0.02 <= lod2_ratio < lod1_ratio):
        raise ValueError(
            f"LOD2 ratio ({lod2_ratio}) must be between 0.02 and LOD1 ratio ({lod1_ratio})."
        )
    if bake_resolution not in {256, 512, 1024, 2048, 4096}:
        raise ValueError(
            f"Bake resolution must be 256, 512, 1024, 2048, or 4096 (got {bake_resolution})."
        )
