"""Pin audit completeness and independently versioned release boundaries."""

from __future__ import annotations

import json
import io
import os
from pathlib import Path
import runpy
import tempfile
import tarfile
import unittest
from unittest.mock import patch
import zipfile

from scripts import ci_quality


class CiQualityTests(unittest.TestCase):
    def test_all_registry_versions_and_distribution_hashes_are_retained(self) -> None:
        packages: list[ci_quality.LockedPackage] = [
            {"name": "local", "version": "1", "source": {}},
            {
                "name": "owned",
                "version": "2",
                "source": {"registry": "https://pypi.org/simple"},
                "sdist": {"hash": "sha256:b"},
                "wheels": [{"hash": "sha256:a"}, {"hash": "sha256:b"}],
            },
            {
                "name": "wheel-only",
                "version": "3",
                "source": {"registry": "https://pypi.org/simple"},
                "wheels": [{"hash": "sha256:c"}],
            },
        ]
        self.assertEqual(
            ci_quality.locked_requirements(packages),
            "owned==2 --hash=sha256:a --hash=sha256:b\nwheel-only==3 --hash=sha256:c\n",
        )
        invalid_cases: list[list[ci_quality.LockedPackage]] = [
            [],
            [packages[0]],
            [{"name": "missing", "version": "1", "source": {"registry": "index"}}],
        ]
        for invalid in invalid_cases:
            with self.subTest(packages=invalid), self.assertRaises(ValueError):
                ci_quality.locked_requirements(invalid)

    def test_each_release_uses_only_its_own_language_version(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "typescript").mkdir()
            (root / "python/src/tree_spec").mkdir(parents=True)
            package = root / "typescript/package.json"
            package.write_text('{"version":"0.4.7"}', encoding="utf-8")
            (root / "python/src/tree_spec/VERSION").write_text("0.5.0\n", encoding="utf-8")
            ci_quality.verify_tag(root, "npm", "ts-v0.4.7")
            ci_quality.verify_tag(root, "pypi", "py-v0.5.0")
            for language, reference in [("npm", "py-v0.4.7"), ("pypi", "py-v0.4.7"), ("unknown", "ts-v0.4.7")]:
                with self.subTest(language=language), self.assertRaises(ValueError):
                    ci_quality.verify_tag(root, language, reference)
            for version in [None, ""]:
                package.write_text(json.dumps({"version": version}), encoding="utf-8")
                with self.subTest(version=version), self.assertRaises(ValueError):
                    ci_quality.verify_tag(root, "npm", "ts-v")

    def test_cli_exports_hashes_to_runner_storage_and_validates_tags(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "python").mkdir()
            (root / "typescript").mkdir()
            (root / "python/uv.lock").write_text(
                '[[package]]\nname="owned"\nversion="1"\nsource={registry="index"}\nsdist={hash="sha256:a"}\n',
                encoding="utf-8",
            )
            (root / "typescript/package.json").write_text('{"version":"0.4.7"}', encoding="utf-8")
            with patch.object(ci_quality, "ROOT", root), patch.dict(os.environ, {"RUNNER_TEMP": directory}):
                with patch("sys.argv", ["ci_quality", "audit"]):
                    ci_quality.main()
                self.assertEqual((root / "tree-spec-audit.txt").read_text(), "owned==1 --hash=sha256:a\n")
                with (
                    patch("sys.argv", ["ci_quality", "npm-tag"]),
                    patch.dict(os.environ, {"GITHUB_REF_NAME": "ts-v0.4.7"}),
                ):
                    ci_quality.main()
            with patch("sys.argv", ["ci_quality", "invalid"]), self.assertRaises(SystemExit):
                runpy.run_path(str(Path(ci_quality.__file__)), run_name="__main__")


class PyPIReleaseArtifactTests(unittest.TestCase):
    metadata = b"Metadata-Version: 2.4\nName: signalsafe-tree-spec\nVersion: 0.4.7\n\nDescription\n"

    def make_release(self, root: Path) -> tuple[Path, Path]:
        version = root / "python/src/tree_spec/VERSION"
        version.parent.mkdir(parents=True)
        version.write_text("0.4.7\n", encoding="utf-8")
        source = root / "python/dist"
        source.mkdir()
        wheel = source / "signalsafe_tree_spec-0.4.7-py3-none-any.whl"
        sdist = source / "signalsafe_tree_spec-0.4.7.tar.gz"
        self.write_wheel(wheel, [self.metadata])
        self.write_sdist(sdist, [tarfile.REGTYPE])
        return wheel, sdist

    def write_wheel(self, path: Path, metadata: list[bytes]) -> None:
        with zipfile.ZipFile(path, "w") as wheel:
            wheel.writestr("tree_spec/__init__.py", "")
            for number, payload in enumerate(metadata):
                wheel.writestr(f"package{number}.dist-info/METADATA", payload)

    def write_sdist(self, path: Path, metadata_types: list[bytes]) -> None:
        with tarfile.open(path, "w:gz") as sdist:
            sdist.addfile(tarfile.TarInfo("package/README.md"), io.BytesIO())
            nested = tarfile.TarInfo("package/src/package.egg-info/PKG-INFO")
            nested.size = len(self.metadata)
            sdist.addfile(nested, io.BytesIO(self.metadata))
            for number, file_type in enumerate(metadata_types):
                entry = tarfile.TarInfo(f"package{number}/PKG-INFO")
                entry.type = file_type
                entry.size = len(self.metadata) if file_type == tarfile.REGTYPE else 0
                sdist.addfile(entry, io.BytesIO(self.metadata))

    def test_cli_stages_only_the_current_wheel_and_sdist_without_changing_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = self.make_release(root)
            normalized = self.metadata.replace(b"signalsafe-tree-spec", b"SignalSafe_Tree.Spec")
            self.write_wheel(paths[0], [normalized])
            with patch.object(ci_quality, "ROOT", root), patch("sys.argv", ["ci_quality", "pypi-artifacts"]):
                ci_quality.main()
            staged = root / "artifacts/pypi-release"
            self.assertEqual({path.name for path in staged.iterdir()}, {path.name for path in paths})
            for path in paths:
                self.assertEqual((staged / path.name).read_bytes(), path.read_bytes())

    def test_release_directory_and_version_must_be_real_and_current(self) -> None:
        for failure in ["empty-version", "missing-directory", "linked-directory"]:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.make_release(root)
                source = root / "python/dist"
                if failure == "empty-version":
                    (root / "python/src/tree_spec/VERSION").write_text("\n", encoding="utf-8")
                else:
                    source.rename(root / "stored-distributions")
                    if failure == "linked-directory":
                        source.symlink_to(root / "stored-distributions", target_is_directory=True)
                with self.assertRaises(ValueError):
                    ci_quality.stage_pypi_distributions(root)
                self.assertFalse((root / "artifacts/pypi-release").exists())

    def test_missing_extra_and_nonregular_distribution_files_fail_before_staging(self) -> None:
        for failure in ["missing", "extra", "wrong-version", "directory", "symlink"]:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                wheel, _ = self.make_release(root)
                if failure == "extra":
                    (wheel.parent / "unexpected.txt").write_text("unexpected", encoding="utf-8")
                elif failure == "wrong-version":
                    wheel.rename(wheel.with_name(wheel.name.replace("0.4.7", "0.4.8")))
                else:
                    wheel.unlink()
                    if failure == "directory":
                        wheel.mkdir()
                    elif failure == "symlink":
                        wheel.symlink_to(root / "python/src/tree_spec/VERSION")
                with self.assertRaises(ValueError):
                    ci_quality.stage_pypi_distributions(root)
                self.assertFalse((root / "artifacts/pypi-release").exists())

    def test_archive_metadata_must_have_one_matching_name_and_version(self) -> None:
        invalid = [
            b"Version: 0.4.7\n",
            b"Name: signalsafe-tree-spec\nName: other\nVersion: 0.4.7\n",
            b"Name: signalsafe-tree-spec\n",
            b"Name: signalsafe-tree-spec\nVersion: 0.4.7\nVersion: 0.4.8\n",
            b"Name: other\nVersion: 0.4.7\n",
            b"Name: signalsafe-tree-spec\nVersion: 0.4.8\n",
        ]
        for metadata in invalid:
            with self.subTest(metadata=metadata), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                wheel, _ = self.make_release(root)
                self.write_wheel(wheel, [metadata])
                with self.assertRaises(ValueError):
                    ci_quality.stage_pypi_distributions(root)
                self.assertFalse((root / "artifacts/pypi-release").exists())

    def test_archive_metadata_must_be_unambiguous_and_regular(self) -> None:
        for failure in ["missing-wheel", "multiple-wheel", "missing-sdist", "multiple-sdist", "linked-metadata"]:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                wheel, sdist = self.make_release(root)
                if failure == "missing-wheel":
                    self.write_wheel(wheel, [])
                elif failure == "multiple-wheel":
                    self.write_wheel(wheel, [self.metadata, self.metadata])
                else:
                    kinds = {
                        "missing-sdist": [],
                        "multiple-sdist": [tarfile.REGTYPE, tarfile.REGTYPE],
                        "linked-metadata": [tarfile.SYMTYPE],
                    }
                    self.write_sdist(sdist, kinds[failure])
                with self.assertRaises(ValueError):
                    ci_quality.stage_pypi_distributions(root)
                self.assertFalse((root / "artifacts/pypi-release").exists())

    def test_unreadable_metadata_and_corrupt_archives_never_stage_a_release(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_release(root)
            with (
                patch("tarfile.TarFile.extractfile", return_value=None),
                self.assertRaisesRegex(ValueError, "unreadable"),
            ):
                ci_quality.stage_pypi_distributions(root)
            self.assertFalse((root / "artifacts/pypi-release").exists())
        for archive_type in ["wheel", "sdist"]:
            with self.subTest(archive_type=archive_type), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                paths = self.make_release(root)
                archive = paths[0] if archive_type == "wheel" else paths[1]
                archive.write_bytes(b"not an archive")
                with self.assertRaises((zipfile.BadZipFile, tarfile.ReadError)):
                    ci_quality.stage_pypi_distributions(root)
                self.assertFalse((root / "artifacts/pypi-release").exists())

    def test_an_existing_staged_directory_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_release(root)
            staged = root / "artifacts/pypi-release"
            staged.mkdir(parents=True)
            preserved = staged / "preserved.txt"
            preserved.write_text("preserve", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                ci_quality.stage_pypi_distributions(root)
            self.assertEqual(preserved.read_text(), "preserve")


if __name__ == "__main__":
    unittest.main()
