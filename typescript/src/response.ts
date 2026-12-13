import { isRecord } from "./guards.js";
import type { NodeResponse, ResponseMatch, TreeSpecIssue, TreeSpecNodeWire } from "./types.js";

export function decodeResponse(value: unknown): NodeResponse | null {
    if (!isRecord(value)) return null;
    if (value.type === "single" && Object.keys(value).length === 1) return { type: "single" };
    if (value.type !== "multiple" || !Array.isArray(value.options) || Object.keys(value).some(key => key !== "type" && key !== "options")) return null;
    const options: {id: string; label: string}[] = [];
    for (const item of value.options) {
        if (!isRecord(item) || typeof item.id !== "string" || !item.id.length || typeof item.label !== "string" || !item.label.length || Object.keys(item).some(key => key !== "id" && key !== "label")) return null;
        options.push({ id: item.id, label: item.label });
    }
    return { type: "multiple", options };
}

export function decodeResponseMatch(value: unknown): ResponseMatch | null {
    if (!isRecord(value) || Object.keys(value).length !== 1) return null;
    if (value.otherwise === true) return { otherwise: true };
    if (!Array.isArray(value.selected) || !value.selected.every((id): id is string => typeof id === "string" && id.length > 0)) return null;
    return { selected: [...value.selected] };
}

/** Generic semantic validation; authoring may temporarily contain incomplete rules. */
export function responseIssues(node: TreeSpecNodeWire, nodeId: string): TreeSpecIssue[] {
    const issues: TreeSpecIssue[] = [];
    const add = (message: string, tail: (string | number)[]) => issues.push({ severity: "error", code: "invalid_response_rule", message, path: ["tree_spec", "nodes", nodeId, ...tail], node_id: nodeId });
    if (node.response?.type !== "multiple") {
        if (node.choices?.some(choice => choice.match !== undefined)) add("Answer matching requires a multiple-selection response.", ["response"]);
        return issues;
    }
    const options = node.response.options;
    const ids = new Set(options.map(option => option.id));
    if (!options.length || ids.size !== options.length) add("Answer options must be nonempty and have unique IDs.", ["response", "options"]);
    const sets = new Set<string>();
    let fallbacks = 0;
    for (const [index, choice] of (node.choices ?? []).entries()) {
        const match = choice.match;
        if (!match) { add("Every route needs an exact answer set or Otherwise.", ["choices", index, "match"]); continue; }
        if ("otherwise" in match) { fallbacks++; continue; }
        if (new Set(match.selected).size !== match.selected.length || match.selected.some(id => !ids.has(id))) add("Answer sets must contain unique known option IDs.", ["choices", index, "match", "selected"]);
        const key = JSON.stringify([...match.selected].sort((left, right) => {
            if (left < right) return -1;
            if (left > right) return 1;
            return 0;
        }));
        if (sets.has(key)) add("Two routes cannot match the same answer set.", ["choices", index, "match"]);
        sets.add(key);
    }
    if (fallbacks !== 1) add("A multiple-selection prompt must have exactly one Otherwise route.", ["choices"]);
    return issues;
}

/** Order-independent exact matching; reject malformed submissions before considering fallback. */
export function resolveResponseChoice(node: TreeSpecNodeWire, selected: readonly string[]): string | null {
    const choices = node.choices;
    if (!choices || node.response?.type !== "multiple") return null;
    const valid = new Set(node.response.options.map(option => option.id));
    if (new Set(selected).size !== selected.length || selected.some(id => !valid.has(id))) return null;
    let fallback: string | null = null;
    let exact: string | null = null;
    for (const choice of choices) {
        if (choice.match && "otherwise" in choice.match) fallback = choice.id;
        if (choice.match && "selected" in choice.match && choice.match.selected.length === selected.length && choice.match.selected.every(id => selected.includes(id))) exact = choice.id;
    }
    return responseIssues(node, "response").length ? null : exact ?? fallback;
}
