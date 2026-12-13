"""Public export contract for tree_spec."""

from __future__ import annotations

import importlib

import tree_spec as pkg


def test_public_all_symbols_are_importable() -> None:
    expected = set(pkg.__all__)
    for name in expected:
        assert hasattr(pkg, name), f"missing export: {name}"
        assert getattr(pkg, name) is not None


def test_public_all_matches_package_module() -> None:
    module = importlib.import_module("tree_spec")
    assert set(module.__all__) == {
        "MAX_AUTHORING_JSON_NUMBER",
        "TreeSpecAuthoringDocument",
        "validate_authoring_document",
        "authoring_json_schema",
        "ABMeta",
        "ABVariant",
        "Choice",
        "Delta",
        "END_NODE_ID",
        "FeedbackDict",
        "LEGACY_END_NODE_ID",
        "MicroFeedback",
        "Node",
        "PatchApplyError",
        "PatchDict",
        "ReplaceMatch",
        "ReplacePatch",
        "ReplaceSet",
        "TREESPEC_WIRE_VERSION",
        "Transition",
        "TreeSpec",
        "TreeSpecBuilder",
        "TreeSpecError",
        "TreeSpecIssue",
        "apply_patch_to_spec_dict",
        "lint_tree_spec",
    }
