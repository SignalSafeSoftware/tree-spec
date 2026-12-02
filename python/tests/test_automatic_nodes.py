import json
from pathlib import Path
import pytest
from tree_spec import TreeSpecBuilder, lint_tree_spec, validate_authoring_document
from tree_spec.builder import TreeSpecError


def fixture():
    return json.loads((Path(__file__).parent / "fixtures/automatic-node-valid.json").read_text())


def test_automatic_contract_and_continuation():
    raw = fixture()
    assert validate_authoring_document(raw) == raw
    builder = TreeSpecBuilder.from_raw(raw)
    assert lint_tree_spec(builder) == []
    assert builder.resolve_automatic_path("intro") == "question"
    assert builder.spec.nodes["intro"].to_api("intro")["next"] == "question"
    builder.spec.nodes["intro"].next = None
    with pytest.raises(TreeSpecError, match="missing its next"):
        builder.resolve_automatic_path("intro")
    builder.spec.nodes["intro"].next = "missing"
    with pytest.raises(TreeSpecError, match="Unknown|not found|Missing"):
        builder.resolve_automatic_path("intro")
    builder.spec.nodes["intro"].next = "intro"
    with pytest.raises(TreeSpecError, match="cycle"):
        builder.resolve_automatic_path("intro")
    assert any(issue.code == "no_terminal_path" for issue in lint_tree_spec(builder))


def test_automatic_diagnostics_and_reachability():
    builder = TreeSpecBuilder.from_raw(fixture())
    builder.spec.wire_version = 2
    builder.spec.nodes["intro"].choices = builder.spec.nodes["question"].choices
    builder.spec.nodes["intro"].response = {"type": "multiple", "options": []}
    builder.spec.nodes["intro"].next = "missing"
    assert len([issue for issue in lint_tree_spec(builder) if issue.code == "invalid_automatic_node"]) == 4
    builder.spec.nodes["intro"].choices = []
    builder.spec.nodes["intro"].next = None
    assert any(issue.code == "invalid_automatic_node" for issue in lint_tree_spec(builder))


def test_v3_with_multiple_response():
    raw = fixture()
    raw["nodes"]["question"]["response"] = {"type": "multiple", "options": [{"id": "a", "label": "A"}]}
    raw["nodes"]["question"]["choices"][0]["match"] = {"otherwise": True}
    assert lint_tree_spec(TreeSpecBuilder.from_raw(raw)) == []
