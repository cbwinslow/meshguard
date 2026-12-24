"""Offline-safe, zero-telemetry Update Checker for MeshGuard (Free & Pro).

Checks the static JSON manifest hosted on GitHub Pages (`docs/updates.json`) ONLY when the
user explicitly clicks 'Check for Updates' — never phones home on startup or sends any user data.
"""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

DEFAULT_UPDATE_MANIFEST_URL = "https://cbwinslow.github.io/meshguard/updates.json"


@dataclass(frozen=True)
class UpdateCheckResult:
    """Result of checking the remote MeshGuard release manifest."""

    checked: bool
    update_available: bool
    current_version: str
    latest_version: str
    changelog_summary: str = ""
    download_url: str = ""
    release_notes_url: str = ""
    message: str = ""


def parse_semver(version: str) -> tuple[int, int, int]:
    """Parse a semantic version string like 'v0.2.1' or '0.2.0' into a 3-int tuple."""
    cleaned = version.strip().lstrip("vV").split("-", 1)[0]
    parts = [int(p) for p in cleaned.split(".") if p.isdigit()]
    while len(parts) < 3:
        parts.append(0)
    return (parts[0], parts[1], parts[2])


def is_newer_version(latest: str, current: str) -> bool:
    """Return True if `latest` is strictly newer than `current`."""
    return parse_semver(latest) > parse_semver(current)


def check_for_updates(
    current_version: str,
    *,
    edition: str = "pro",
    manifest_url: str = DEFAULT_UPDATE_MANIFEST_URL,
    timeout_seconds: int = 8,
) -> UpdateCheckResult:
    """Fetch the static MeshGuard release manifest and compare against current_version."""
    try:
        req = urllib.request.Request(
            manifest_url,
            headers={"User-Agent": f"MeshGuard/{current_version}"},
        )
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        return UpdateCheckResult(
            checked=False,
            update_available=False,
            current_version=current_version,
            latest_version=current_version,
            message=f"Could not check for updates (offline or unreachable): {exc}",
        )

    latest = str(data.get("latest_version", current_version)).strip()
    summary = str(data.get("changelog_summary", "")).strip()
    dl_key = "pro_download_url" if edition.lower() == "pro" else "free_download_url"
    dl_url = str(data.get(dl_key, data.get("release_notes_url", ""))).strip()
    notes_url = str(data.get("release_notes_url", "")).strip()

    newer = is_newer_version(latest, current_version)
    if newer:
        msg = f"Update available: v{latest} (you have v{current_version}). {summary}".strip()
    else:
        msg = f"You are up to date (MeshGuard v{current_version})."

    return UpdateCheckResult(
        checked=True,
        update_available=newer,
        current_version=current_version,
        latest_version=latest,
        changelog_summary=summary,
        download_url=dl_url,
        release_notes_url=notes_url,
        message=msg,
    )
