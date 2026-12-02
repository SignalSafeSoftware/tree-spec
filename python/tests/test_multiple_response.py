import json
from pathlib import Path
import pytest
from tree_spec import TreeSpec, TreeSpecBuilder, lint_tree_spec, validate_authoring_document
from tree_spec.models import Node
from tree_spec.response import resolve_response_choice, response_diagnostics


def fixture():
    return json.loads((Path(__file__).parent / "fixtures/multiple-response-valid.json").read_text())


def test_contract_roundtrip():
    raw = fixture()
    assert validate_authoring_document(raw) == raw
    spec = TreeSpec.parse_tree_spec(raw)
    assert spec.model_dump(exclude_none=True)["nodes"]["question"]["response"] == raw["nodes"]["question"]["response"]
    assert lint_tree_spec(TreeSpecBuilder.from_raw(raw)) == []
    assert spec.nodes["question"].to_api("question")["response"] == raw["nodes"]["question"]["response"]


@pytest.mark.parametrize(
    ("answers", "route"),
    [
        (["1", "4"], "risk"),
        (["4", "1"], "risk"),
        (["2", "5"], "success"),
        (["3"], "compromised"),
        (["2", "3", "5"], "otherwise"),
        ([], "otherwise"),
        (["1", "2", "3", "4", "5"], "otherwise"),
        (["unknown"], None),
        (["2", "2", "5"], None),
    ],
)
def test_routing(answers, route):
    node = TreeSpec.parse_tree_spec(fixture()).nodes["question"]
    assert resolve_response_choice(node, answers) == route


def test_requires_new_wire_version():
    raw = fixture()
    raw.pop("wire_version")
    with pytest.raises(ValueError, match="wire_version 2"):
        TreeSpec.parse_tree_spec(raw)


def test_invalid_rules_match_typescript_paths():
    raw = fixture()["nodes"]["question"]
    raw["choices"] = [
        {"id": "a", "label": "A", "match": {"selected": ["missing", "missing"]}},
        {"id": "b", "label": "B", "match": {"selected": ["missing", "missing"]}},
        {"id": "c", "label": "C"},
    ]
    node = Node.model_validate(raw)
    assert [path for _, path in response_diagnostics(node)] == [
        ("choices", 0, "match", "selected"),
        ("choices", 1, "match", "selected"),
        ("choices", 1, "match"),
        ("choices", 2, "match"),
        ("choices",),
    ]
    assert resolve_response_choice(node, ["1"]) is None


def test_empty_and_duplicate_options_and_single_response():
    raw = fixture()["nodes"]["question"]
    raw["response"]["options"] = []
    assert response_diagnostics(Node.model_validate(raw))[0][1] == ("response", "options")
    raw["response"] = {"type": "multiple", "options": [{"id": "1", "label": "A"}, {"id": "1", "label": "B"}]}
    assert response_diagnostics(Node.model_validate(raw))[0][1] == ("response", "options")
    assert resolve_response_choice(Node(type="prompt", prompt="Hi", choices=[]), []) is None
    raw = fixture()["nodes"]["question"]
    raw["response"] = {"type": "single"}
    assert response_diagnostics(Node.model_validate(raw))[0][1] == ("response",)
    raw = fixture()["nodes"]["question"]
    raw["choices"].append({"id": "empty", "label": "No answers", "match": {"selected": []}})
    assert resolve_response_choice(Node.model_validate(raw), []) == "empty"


@pytest.mark.parametrize("value", [1, False, "true", None])
def test_otherwise_requires_json_boolean_true(value):
    raw = fixture()
    raw["nodes"]["question"]["choices"][-1]["match"] = {"otherwise": value}
    with pytest.raises(ValueError):
        TreeSpec.parse_tree_spec(raw)
    with pytest.raises(ValueError):
        validate_authoring_document(raw)


PARITY_CASES = json.loads((Path(__file__).parent / "fixtures/multiple-response-cases.json").read_text())


@pytest.mark.parametrize("case", PARITY_CASES, ids=lambda case: case["name"])
def test_semantic_diagnostics_match_typescript(case):
    builder = TreeSpecBuilder.from_raw(case["value"])
    issues = [issue for issue in lint_tree_spec(builder) if issue.code == "invalid_response_rule"]
    assert [list(issue.path) for issue in issues] == case["paths"]
