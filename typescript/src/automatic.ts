import { AUTOMATIC_NODE_WIRE_VERSION } from './constants.js';
import type { TreeSpecIssue, TreeSpecWire } from './types.js';

/** Display-only nodes have a single automatic continuation, never learner choices. */
export function automaticNodeIssues(spec: TreeSpecWire): TreeSpecIssue[] {
    const issues: TreeSpecIssue[] = [];
    for (const [id, node] of Object.entries(spec.nodes)) {
        if (node.type !== 'node') continue;
        const add = (message: string, field?: string) => issues.push({ severity: 'error', code: 'invalid_automatic_node', message, node_id: id, path: ['tree_spec', 'nodes', id, ...(field ? [field] : [])] });
        if (spec.wire_version !== AUTOMATIC_NODE_WIRE_VERSION) add('Automatic nodes require wire_version 3.');
        if ((node.choices?.length ?? node.options?.length ?? 0) > 0) add('Automatic nodes cannot have choices.', 'choices');
        if (node.response?.type === 'multiple') add('Automatic nodes cannot request a response.', 'response');
        if (!node.next || !Object.hasOwn(spec.nodes, node.next)) add('Select an existing next node.', 'next');
    }
    return issues;
}

/** Resolve automatic continuation without choices; invalid or cyclic paths fail closed. */
export function resolveAutomaticPath(spec: TreeSpecWire, start: string): string | null {
    const seen = new Set<string>();
    let id = start;
    while (true) {
        const node = Object.hasOwn(spec.nodes, id) ? spec.nodes[id] : undefined;
        if (!node || seen.has(id)) return null;
        if (node.type !== 'node') return id;
        seen.add(id);
        if (!node.next) return null;
        id = node.next;
    }
}
