"""Pin audit completeness and independently versioned release boundaries."""

from __future__ import annotations

import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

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


if __name__ == "__main__":
    unittest.main()
