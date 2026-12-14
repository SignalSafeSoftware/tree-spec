import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => vi.restoreAllMocks());

describe("executable public-contract examples", () => {
    it("compiles the authoring graph without copying editor-only positions into transitions", async () => {
        const logged = vi.spyOn(console, "log").mockImplementation(() => {});
        await import("../examples/authoring-graph");
        expect(logged).toHaveBeenCalledWith([
            { from: ["triage", "escalate"], to: "follow_up" },
            { from: ["triage", "ignore"], to: "END", outcome: "compromised" },
        ]);
    });
    it("round-trips the minimal public wire and reports no lint issues", async () => {
        const logged = vi.spyOn(console, "log").mockImplementation(() => {});
        await import("../examples/basic-roundtrip");
        expect(logged.mock.calls).toEqual([
            [[{ id: "inspect", label: "Inspect sender" }]],
            [[{ from: ["start", "inspect"], to: "END", outcome: "safe" }]],
            [[]],
        ]);
    });
    it("keeps both terminal outcomes and their opaque rendering hints", async () => {
        vi.spyOn(console, "log").mockImplementation(() => {});
        const { branchingOutcomesWire } = await import("../examples/branching-outcomes");
        expect(branchingOutcomesWire.transitions.map(edge => edge.outcome)).toEqual(["safe", "at_risk"]);
        expect(branchingOutcomesWire.nodes.inbox.render_hints).toEqual({ layout: "two-column" });
    });
    it("demonstrates normalization of existing legacy wire values", async () => {
        const logged = vi.spyOn(console, "log").mockImplementation(() => {});
        await import("../examples/legacy-options-normalization");
        expect(logged.mock.calls).toEqual([[[{ id: "go", label: "Continue" }]], [true]]);
    });
    it("checks unknown input shape separately from graph validity", async () => {
        const logged = vi.spyOn(console, "log").mockImplementation(() => {});
        const { validateExampleInput } = await import("../examples/lint-and-guard");
        expect(logged.mock.calls).toEqual([["END"], ["__END__"]]);
        expect(() => validateExampleInput(null)).toThrow("minimal TreeSpec guard");
        expect(() => validateExampleInput({
            start_node: "a", nodes: {}, transitions: [{ from: ["a", "go"], to: "END" }],
        })).toThrow("missing required outcome");
    });
    it("preserves all named nodes and five outcome transitions in the incident example", async () => {
        vi.spyOn(console, "log").mockImplementation(() => {});
        const example = await import("../examples/multi-node-incident-flow");
        expect(example.multiNodeIncidentIssues).toEqual([]);
        expect(Object.keys(example.multiNodeIncidentRoundTrip.nodes)).toEqual(["triage", "investigate", "recovery"]);
        expect(example.multiNodeIncidentWire.transitions).toHaveLength(5);
        expect(example.multiNodeIncidentWire._meta).toEqual({ template: "incident-response", versionLabel: "example-v2" });
    });
});
