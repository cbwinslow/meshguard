"""Cross-platform 1-click MeshGuard installer for Blender 4.0+ (Linux, macOS, Windows).

Can be run standalone (`python3 scripts/install_meshguard.py`) or via `meshguard install-blender`.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import zipfile
from pathlib import Path

from meshguard_core.blender_runner import find_blender_executable, run_blender_script


def discover_blender_addon_dirs() -> list[Path]:
    """Discover installed Blender 4.0+ user add-on directories on Linux, macOS, and Windows."""
    system = platform.system()
    if system == "Windows":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        root = base / "Blender Foundation" / "Blender"
    elif system == "Darwin":
        root = Path.home() / "Library" / "Application Support" / "Blender"
    else:
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        root = xdg / "blender"

    if not root.is_dir():
        return []

    found: list[Path] = []
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        parts = entry.name.split(".")
        if len(parts) >= 2 and parts[0].isdigit() and int(parts[0]) >= 4:
            found.append(entry / "scripts" / "addons")
    return found


def install_zip_to_dir(zip_path: Path, addons_dir: Path) -> Path:
    """Extract a MeshGuard .zip package cleanly into the target Blender add-ons directory."""
    if not zip_path.is_file():
        raise FileNotFoundError(f"Add-on .zip not found: {zip_path}")
    addons_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        top_dirs = {Path(name).parts[0] for name in zf.namelist() if Path(name).parts}
        if len(top_dirs) != 1:
            raise ValueError(f"Expected single top-level module in {zip_path}, got {top_dirs}")
        module_name = next(iter(top_dirs))
        target_pkg = addons_dir / module_name
        if target_pkg.exists():
            shutil.rmtree(target_pkg)
        zf.extractall(addons_dir)
    return addons_dir / module_name


def enable_addon_in_blender(module_name: str, blender_bin: Path | None = None) -> None:
    """Enable the installed add-on in Blender user preferences headlessly."""
    import tempfile

    exe = find_blender_executable(blender_bin)
    with tempfile.TemporaryDirectory(prefix="meshguard_install_") as tmp:
        script = Path(tmp) / "enable_addon.py"
        script.write_text(
            f"import bpy\n"
            f"bpy.ops.preferences.addon_enable(module={module_name!r})\n"
            f"bpy.ops.wm.save_userpref()\n",
            encoding="utf-8",
        )
        run_blender_script(script, blender_bin=exe, timeout_seconds=60)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="1-Click Cross-Platform MeshGuard Installer for Blender 4.0+.",
    )
    parser.add_argument(
        "--zip",
        dest="zip_path",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "dist" / "meshguard_pro-0.2.0.zip",
        help="Path to meshguard_pro-*.zip or meshguard_free-*.zip.",
    )
    parser.add_argument(
        "--addons-dir",
        type=Path,
        default=None,
        help="Optional explicit Blender scripts/addons directory.",
    )
    parser.add_argument(
        "--enable",
        action="store_true",
        help="Also enable the add-on in Blender user preferences automatically.",
    )
    args = parser.parse_args(argv)

    targets = [args.addons_dir] if args.addons_dir else discover_blender_addon_dirs()
    if not targets:
        raise SystemExit(
            "No Blender 4.0+ config folder found. Pass --addons-dir or install via "
            "Blender -> Edit -> Preferences -> Add-ons -> Install..."
        )

    for target_dir in targets:
        installed = install_zip_to_dir(args.zip_path.resolve(), target_dir)
        print(f"Installed {installed.name} -> {installed}")
        if args.enable:
            enable_addon_in_blender(installed.name)
            print(f"Enabled {installed.name} in Blender user preferences.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
