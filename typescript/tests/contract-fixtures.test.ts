/**
 * Legacy contract fixture smoke tests. Full parity coverage lives in
 * `parity-fixtures.test.ts`; mirrored JSON is in `tests/fixtures/` (see README).
 */
import { describe, expect, it } from "vitest";
import { TREESPEC_WIRE_VERSION } from "../src/constants";
import { lintTreeSpecWire } from "../src/lint";
import type { TreeSpecWire } from "../src/types";

describe("TreeSpec contract fixtures (shared with Python)", () => {
    it("treats missing wire_version as implicit v1 (no version issues)", () => {
        const raw: TreeSpecWire = {
            start_node: "s",
            nodes: {
                s: { type: "prompt", prompt: "Hi", choices: [] },
            },
            transitions: [],
        };
        const issues = lintTreeSpecWire(raw);
        expect(issues.some((i) => i.message.includes("wire_version"))).toBe(
            false,
        );
    });

    it("documents TREESPEC_WIRE_VERSION for drift checks", () => {
        expect(TREESPEC_WIRE_VERSION).toBe(1);
    });
});
