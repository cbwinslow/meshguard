"""Fail-fast headless Blender subprocess runner for CLI and automated tests."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


class BlenderExecutionError(RuntimeError):
    """Raised when Blender cannot be found or exits with a non-zero status."""


@dataclass(frozen=True)
class BlenderRunResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str


def find_blender_executable(explicit_path: str | Path | None = None) -> Path:
    """Locate the Blender binary or fail fast with an actionable error."""
    candidate = explicit_path or os.environ.get("MESHGUARD_BLENDER_BIN") or shutil.which("blender")
    if not candidate:
        raise BlenderExecutionError(
            "Blender executable not found. Install Blender 4.0+ or set MESHGUARD_BLENDER_BIN."
        )
    path = Path(candidate)
    if not path.is_file():
        raise BlenderExecutionError(f"Blender executable does not exist at: {path}")
    return path


def run_blender_script(
    script_path: str | Path,
    script_args: list[str] | None = None,
    *,
    blender_bin: str | Path | None = None,
    timeout_seconds: int = 120,
    extra_pythonpath: list[str | Path] | None = None,
) -> BlenderRunResult:
    """Execute a Python script inside Blender headlessly (--background --factory-startup)."""
    blender = find_blender_executable(blender_bin)
    script = Path(script_path).resolve()
    if not script.is_file():
        raise FileNotFoundError(f"Blender script not found: {script}")

    cmd = [
        str(blender),
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        str(script),
    ]
    if script_args:
        cmd.append("--")
        cmd.extend(script_args)

    env = os.environ.copy()
    if extra_pythonpath:
        paths = [str(Path(p).resolve()) for p in extra_pythonpath]
        existing = env.get("PYTHONPATH")
        if existing:
            paths.append(existing)
        env["PYTHONPATH"] = os.pathsep.join(paths)

    completed = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
        env=env,
        check=False,
    )
    result = BlenderRunResult(
        command=cmd,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )
    if completed.returncode != 0:
        raise BlenderExecutionError(
            f"Blender exited with code {completed.returncode} running {script.name}.\n"
            f"STDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}"
        )
    return result
