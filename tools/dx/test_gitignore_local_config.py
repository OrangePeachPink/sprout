"""Regression tests for #1724: local-operator config is fenced at any depth.

A `.gitignore` pattern containing a slash is anchored to the directory that holds the
file, so `config/devices.local.json` never matched the live registry under
`tools/analytics/config/`. The fence has to hold in every `config/` directory, and the
backup/parked siblings must not slip through either.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]

# Every local-operator file the fence names, plus the variants that live beside it.
_LOCAL_NAMES = (
    "devices.local.json",
    "location.local.json",
    "plant_profiles.local.json",
    "watering_log.local.jsonl",
    "identifiers.local.txt",
    "devices.local.json.bak-20260706_200920",
    "devices.local.json.v5-parked-20260720",
)


def _is_ignored(rel_path: str) -> bool:
    """Ask git itself — the same semantics that decide what `git add -A` would take."""
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "--quiet", rel_path],
        cwd=_REPO,
        check=False,
    )
    return result.returncode == 0


def test_local_config_is_ignored_at_the_root_and_at_any_depth() -> None:
    for name in _LOCAL_NAMES:
        for rel in (f"config/{name}", f"tools/analytics/config/{name}"):
            assert _is_ignored(rel), f"{rel} is not gitignored"


def test_committed_templates_stay_tracked() -> None:
    for rel in (
        "config/devices.example.json",
        "config/location.example.json",
        "config/plant_profiles.example.json",
        "config/photos/.gitkeep",
        "tools/analytics/config/devices.example.json",
    ):
        assert not _is_ignored(rel), f"{rel} must not be gitignored"
