"""Exact, order-independent answer-set routing shared with the TypeScript contract."""

from tree_spec.models import Node


def response_diagnostics(node: Node) -> list[tuple[str, tuple[str | int, ...]]]:
    response = node.response
    if response is None or response["type"] == "single":
        return (
            [("Answer matching requires a multiple-selection response.", ("response",))]
            if any(choice.match is not None for choice in node.choices)
            else []
        )
    errors: list[tuple[str, tuple[str | int, ...]]] = []
    options = response["options"]
    ids = {option["id"] for option in options}
    if not options or len(ids) != len(options):
        errors.append(("Answer options must be nonempty and have unique IDs.", ("response", "options")))
    errors.extend(_multiple_route_diagnostics(node, ids))
    return errors


def _multiple_route_diagnostics(node: Node, ids: set[str]) -> list[tuple[str, tuple[str | int, ...]]]:
    errors: list[tuple[str, tuple[str | int, ...]]] = []
    sets: set[frozenset[str]] = set()
    fallbacks = 0
    for index, choice in enumerate(node.choices):
        match = choice.match
        if match is None:
            errors.append(("Every route needs an exact answer set or Otherwise.", ("choices", index, "match")))
            continue
        if "otherwise" in match:
            fallbacks += 1
            continue
        selected = match["selected"]
        key = frozenset(selected)
        if len(key) != len(selected) or not key.issubset(ids):
            errors.append(
                ("Answer sets must contain unique known option IDs.", ("choices", index, "match", "selected"))
            )
        if key in sets:
            errors.append(("Two routes cannot match the same answer set.", ("choices", index, "match")))
        sets.add(key)
    if fallbacks != 1:
        errors.append(("A multiple-selection prompt must have exactly one Otherwise route.", ("choices",)))
    return errors


def resolve_response_choice(node: Node, selected: list[str]) -> str | None:
    if response_diagnostics(node) or node.response is None or node.response["type"] != "multiple":
        return None
    ids = {option["id"] for option in node.response["options"]}
    answers = set(selected)
    if len(answers) != len(selected) or not answers.issubset(ids):
        return None
    fallback: str | None = None
    for choice in node.choices:
        match = choice.match
        if match is not None and "otherwise" in match:
            fallback = choice.id
        elif match is not None and answers == set(match["selected"]):
            return choice.id
    return fallback
