"""Own the locked audit export and language-specific release identity checks."""

from __future__ import annotations

import argparse
from email.parser import BytesParser
import json
import os
import re
import shutil
import stat
import tarfile
import tomllib
from pathlib import Path, PurePosixPath
from typing import NotRequired, TypedDict
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PYPI_DISTRIBUTION = "signalsafe-tree-spec"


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


def distribution_identity(path: Path) -> tuple[str, str]:
    """Read one unambiguous package identity without extracting archive members."""
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as wheel:
            metadata = [name for name in wheel.namelist() if name.endswith(".dist-info/METADATA")]
            if len(metadata) != 1:
                raise ValueError("Wheel must contain one package metadata record")
            payload = wheel.read(metadata[0])
    else:
        with tarfile.open(path, "r:gz") as sdist:
            records = [
                member for member in sdist.getmembers()
                if len(PurePosixPath(member.name).parts) == 2 and member.name.endswith("/PKG-INFO")
            ]
            if len(records) != 1 or not records[0].isfile():
                raise ValueError("Source distribution must contain one regular root metadata record")
            stream = sdist.extractfile(records[0])
            if stream is None:
                raise ValueError("Source distribution metadata is unreadable")
            with stream:
                payload = stream.read()
    message = BytesParser().parsebytes(payload)
    names = [value for key, value in message.raw_items() if key.lower() == "name"]
    versions = [value for key, value in message.raw_items() if key.lower() == "version"]
    if len(names) != 1 or len(versions) != 1:
        raise ValueError("Distribution metadata must identify one name and version")
    return names[0], versions[0]


def stage_pypi_distributions(root: Path) -> None:
    """Stage only the current regular wheel and sdist for immutable CI upload."""
    version = (root / "python/src/tree_spec/VERSION").read_text(encoding="utf-8").strip()
    if not version:
        raise ValueError("Python release version is empty")
    stem = f"{PYPI_DISTRIBUTION.replace('-', '_')}-{version}"
    source = root / "python/dist"
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Python distribution directory must be a real directory")
    paths = sorted(source.iterdir())
    if {path.name for path in paths} != {f"{stem}-py3-none-any.whl", f"{stem}.tar.gz"}:
        raise ValueError("Build exactly the current Python wheel and source distribution")
    for path in paths:
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError("Release distributions must be regular files")
        name, actual_version = distribution_identity(path)
        if re.sub(r"[-_.]+", "-", name).lower() != PYPI_DISTRIBUTION or actual_version != version:
            raise ValueError("Distribution identity differs from the Python release")
    destination = root / "artifacts/pypi-release"
    destination.mkdir(parents=True)
    for path in paths:
        with path.open("rb") as original, (destination / path.name).open("xb") as staged:
            shutil.copyfileobj(original, staged)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["audit", "npm-tag", "pypi-tag", "pypi-artifacts"])
    operation = parser.parse_args().operation
    if operation == "audit":
        lock = tomllib.loads((ROOT / "python/uv.lock").read_text(encoding="utf-8"))
        destination = Path(os.environ["RUNNER_TEMP"]) / "tree-spec-audit.txt"
        destination.write_text(locked_requirements(lock["package"]), encoding="utf-8")
    elif operation == "pypi-artifacts":
        stage_pypi_distributions(ROOT)
    else:
        verify_tag(ROOT, operation.removesuffix("-tag"), os.environ["GITHUB_REF_NAME"])


if __name__ == "__main__":
    main()
