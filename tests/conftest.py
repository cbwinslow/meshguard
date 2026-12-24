"""Shared pytest fixtures for MeshGuard Free (MIT) tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from meshguard_core.blender_runner import find_blender_executable, run_blender_script

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURE_SCRIPT = REPO_ROOT / "tests" / "fixtures" / "make_test_meshes.py"


@pytest.fixture(scope="session")
def blender_bin() -> Path:
    return find_blender_executable()


@pytest.fixture(scope="session")
def synthetic_meshes(
    tmp_path_factory: pytest.TempPathFactory,
    blender_bin: Path,
) -> dict[str, Path]:
    out_dir = tmp_path_factory.mktemp("synthetic_meshes")
    run_blender_script(FIXTURE_SCRIPT, script_args=[str(out_dir)], blender_bin=blender_bin)
    return {
        "clean_crate": out_dir / "clean_crate.glb",
        "broken_ai_prop": out_dir / "broken_ai_prop.glb",
        "high_poly_blob": out_dir / "high_poly_blob.glb",
    }
