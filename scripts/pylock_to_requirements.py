#!/usr/bin/env python3
"""Export locked PEP 751 packages to a pip requirements file for Snyk."""

from __future__ import annotations

import argparse
import re
import tomllib
from pathlib import Path
from typing import Any

PACKAGE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# pylock stores concrete PEP 440 versions, not specifiers: allow common epoch,
# prerelease, postrelease, and local-version characters while rejecting `*`.
PACKAGE_VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+!_-]*$")


def _validated_marker(marker: Any, name: str) -> str:
    """Return a single-line environment marker or refuse to emit one."""
    if not isinstance(marker, str) or "\n" in marker or "\r" in marker:
        raise ValueError(f"invalid environment marker for {name}")
    return marker


def _validated_requirement(package: Any) -> str:
    """Render one lock entry as an exact pin, validating every field."""
    if not isinstance(package, dict):
        raise ValueError("pylock.toml package entries must be tables")
    name = package.get("name")
    version = package.get("version")
    if not isinstance(name, str) or not PACKAGE_NAME.fullmatch(name):
        raise ValueError("pylock.toml package names must be valid distribution names")
    if not isinstance(version, str) or not PACKAGE_VERSION.fullmatch(version):
        raise ValueError(f"invalid locked version for {name}")
    requirement = f"{name}=={version}"
    marker = package.get("marker")
    if marker is not None:
        requirement += f" ; {_validated_marker(marker, name)}"
    return requirement


def requirements_from_lock(lock: dict[str, Any]) -> str:
    """Render every locked package as an exact pin, preserving environment markers."""
    packages = lock.get("packages")
    if not isinstance(packages, list):
        raise ValueError("pylock.toml must contain a packages array")
    requirements = [_validated_requirement(package) for package in packages]
    return "\n".join(sorted(requirements, key=str.casefold)) + "\n"


def _resolve_workspace_path(path: Path) -> Path:
    """Resolve a CLI-supplied path and refuse anything outside the workspace.

    The exporter is invoked from CI with lock and output paths that must live
    inside the checkout. Resolving the path and bounding it to the current
    workspace stops a crafted argument (an absolute path or a ``..`` segment)
    from reading or overwriting files elsewhere on the runner.
    """
    workspace = Path.cwd().resolve()
    resolved = path.resolve()
    if not resolved.is_relative_to(workspace):
        raise ValueError(f"refusing path outside the workspace: {path}")
    return resolved


def export_file(lock_path: Path, output_path: Path) -> None:
    """Read the locked pylock file and write exact pins inside the workspace."""
    source = _resolve_workspace_path(lock_path)
    target = _resolve_workspace_path(output_path)
    lock = tomllib.loads(source.read_text(encoding="utf-8"))
    target.write_text(requirements_from_lock(lock), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lock", type=Path, help="PEP 751 pylock.toml file")
    parser.add_argument("output", type=Path, help="pip requirements output path")
    args = parser.parse_args()

    export_file(args.lock, args.output)


if __name__ == "__main__":
    main()
