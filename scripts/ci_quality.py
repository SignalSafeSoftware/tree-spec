"""Own the locked audit export and language-specific release identity checks."""

from __future__ import annotations

import argparse
import json
import os
import tomllib
from pathlib import Path
from typing import NotRequired, TypedDict

ROOT = Path(__file__).resolve().parents[1]


class Distribution(TypedDict):
    hash: str


class PackageSource(TypedDict, total=False):
    registry: str


class LockedPackage(TypedDict):
    name: str
    version: str
    source: PackageSource
    sdist: NotRequired[Distribution]
    wheels: NotRequired[list[Distribution]]


def locked_requirements(packages: list[LockedPackage]) -> str:
    """Audit all registry versions and platforms using only the frozen artifact hashes."""
    lines = []
    for package in packages:
        if "registry" not in package["source"]:
            continue
        distributions = [package.get("sdist"), *package.get("wheels", [])]
        hashes = sorted({item["hash"] for item in distributions if item})
        if not hashes:
            raise ValueError(f"Missing locked hashes for {package['name']}")
        lines.append(f"{package['name']}=={package['version']} " + " ".join(f"--hash={value}" for value in hashes))
    if not lines:
        raise ValueError("No locked registry versions to audit")
    return "\n".join(lines) + "\n"


def verify_tag(root: Path, language: str, reference: str) -> None:
    """Require the correct language's independently versioned registry identity."""
    if language == "npm":
        version = json.loads((root / "typescript/package.json").read_text(encoding="utf-8"))["version"]
        prefix = "ts-v"
    elif language == "pypi":
        version = (root / "python/src/tree_spec/VERSION").read_text(encoding="utf-8").strip()
        prefix = "py-v"
    else:
        raise ValueError("Unknown release language")
    if not isinstance(version, str) or not version or reference != prefix + version:
        raise ValueError("Release tag must match the owning language's package version")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["audit", "npm-tag", "pypi-tag"])
    operation = parser.parse_args().operation
    if operation == "audit":
        lock = tomllib.loads((ROOT / "python/uv.lock").read_text(encoding="utf-8"))
        destination = Path(os.environ["RUNNER_TEMP"]) / "tree-spec-audit.txt"
        destination.write_text(locked_requirements(lock["package"]), encoding="utf-8")
    else:
        verify_tag(ROOT, operation.removesuffix("-tag"), os.environ["GITHUB_REF_NAME"])


if __name__ == "__main__":
    main()
