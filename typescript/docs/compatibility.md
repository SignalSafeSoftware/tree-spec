# TreeSpec unknown-field compatibility

## Node.js runtime compatibility

The published ESM package requires Node.js >=19.0.0 and has no production
dependencies. CI installs its tarball into an isolated consumer with
`npm install --engine-strict`, then exercises parsing, invalid-input diagnostics,
compile/decompile round-trips, legacy terminal normalization, and Web Crypto UUID
generation on Node 19.0.0 and the latest Node 19, 20, 21, 22, 23, and 24 releases.

Build and Vitest coverage jobs use Node 22/24; their development dependencies are
not installed in the runtime compatibility consumer. Use Node 24 for development.
Node 19 compatibility does not extend the upstream runtime's security support.


This document describes how **unknown JSON fields** (keys not defined in the TreeSpec wire contract) are handled in `@signalsafe/tree-spec` (TypeScript) and how that compares to [`signalsafe-tree-spec`](https://github.com/SignalSafeSoftware/tree-spec/tree/main/python) (Python / Pydantic).

**Policy summary**

| Layer | Unknown fields |
| ----- | -------------- |
| **Stable contract** | Only documented wire keys are guaranteed across tools and languages. |
| **Extension / product metadata** | Prefer `_meta` (and documented namespaces such as `_meta.graph_editor`). |
| **Parse / guard** | Strict decoders reject malformed known fields while allowing unknown extension keys; legacy guards remain permissive. |
| **Lint** | Graph lints report structural issues with stable codes/paths and ignore unknown keys. |
| **Round-trip through models** | Unknown keys are **not preserved** except in documented opaque buckets (see below). |

Python parity details live in the mirrored doc in `tree-spec/python/docs/compatibility.md`.

---

## TypeScript (`@signalsafe/tree-spec`)

### Parse and guard

- `isTreeSpecWire(value)` remains a lightweight guard that checks an object with `start_node` and `nodes`. **Unknown root keys are allowed.**
- `parseTreeSpecWire(value)` is the strict untrusted-input decoder. It validates
  known fields, preserves documented opaque buckets, normalizes legacy forms,
  and returns structured issues with stable `code` and `path` values.

### Lint (`lintTreeSpecWire`)

`lintTreeSpecWire` validates a small set of **known** wire rules:

- `wire_version` shape and supported value
- END transitions must include `outcome`

**Unknown fields are not linted** (no warning, no error).

`lintTreeSpecGraph` is the separate generic graph pass. It reports duplicate
choices and transition sources, unknown endpoints, missing choice transitions,
unreachable nodes, and reachable nodes without a terminal path. Cycles are
allowed when every reachable node has a route to `END`; a cycle with no exit
receives `no_terminal_path`.

### Compile / decompile (`compileTreeSpec` / `decompileTreeSpec`)

The authoring graph (`TreeGraph`) is a **whitelisted projection** of wire JSON. A compile → decompile → compile round-trip **drops** keys that are not mapped into the graph model, except where noted below.

| Location | Unknown field example | Round-trip through compile/decompile |
| -------- | --------------------- | ------------------------------------ |
| **Root** | `"product_id": "x"` | **Dropped** |
| **Root** | `"_meta": { "custom": 1 }` | **Preserved** (`TreeGraph._meta`) |
| **Root** | `"_ab": { ... }` | **Preserved** (`TreeGraph._ab`) |
| **Node** | `"nodes.s.legacy_flag": true` | **Dropped** |
| **Node** | `"render_hints": { "theme": {}, "editor": {} }` | **Preserved** (opaque object; nested unknown keys kept) |
| **Choice** | `"choices[].tooltip": "x"` | **Dropped** |
| **Choice** | `"choices[].render_hints"` | **Preserved** |
| **Choice** | `"choices[].feedback"` | **Preserved** (Prompt 14+) |
| **Transition** | `"transitions[].note": "x"` | **Dropped** |
| **Transition** | `"feedback"`, `"delta"`, `"lessons_triggered"` | **Preserved** (Prompt 14+) |
| **Feedback object** | `"feedback": { "title": "Hi", "vendor_tag": "x" }` | **Preserved as opaque JSON** (whole object stored on graph transition/choice) |

**Important:** Passing wire JSON through compile/decompile is **lossy** for unknown keys. Hosts that must retain arbitrary extensions should either keep the original wire dict or store extensions under `_meta`.

### Known optional wire fields (stable round-trip)

These are **not** unknown — they are part of the contract and round-trip since `@signalsafe/tree-spec@0.3.3`:

- `transitions[].feedback`, `delta`, `lessons_triggered`
- `choices[].feedback`

At runtime, `@signalsafe/simulator-core` resolves feedback with **transition first, then choice** (`resolveFeedbackForTransition`). Compile/decompile does not merge or prioritize.

---

## Python (`signalsafe-tree-spec`) — comparison

| Location | TypeScript | Python (Pydantic `extra="ignore"`) |
| -------- | ---------- | ------------------------------------- |
| Root unknown key | Allowed; dropped on compile/decompile | **Ignored on parse**; absent from `model_dump()` |
| `_meta` unknown nested keys | Preserved | **Preserved** (`meta: Dict[str, object]`) |
| Node `render_hints` unknown nested keys | Preserved | **Preserved** |
| Node unknown top-level key | Dropped on compile/decompile | **Ignored on parse** |
| Choice `render_hints` | Preserved | **Not modeled** — ignored on parse (editor-only in TS stack) |
| Choice unknown key | Dropped on compile/decompile | **Ignored on parse** |
| Transition unknown key | Dropped on compile/decompile | **Ignored on parse** |
| Feedback unknown nested key | Preserved (opaque object) | **Stripped** (`MicroFeedback` uses `extra="ignore"`) |

These differences are **accepted** for now: Python models validate known feedback shape; TypeScript keeps feedback as opaque `unknown` for forward compatibility.

---

## Examples

### Accepted — extension under `_meta`

```json
{
  "start_node": "s",
  "nodes": { "s": { "type": "prompt", "prompt": "Hi", "choices": [] } },
  "transitions": [],
  "_meta": { "authoring_tool": "demo", "custom_bucket": { "any": "json" } }
}
```

Both TS compile/decompile and Python parse preserve `_meta` / custom nested keys.

### Accepted — unknown root key (not rejected)

```json
{
  "start_node": "s",
  "nodes": { "s": { "type": "prompt", "prompt": "Hi", "choices": [] } },
  "transitions": [],
  "experimental_flag": true
}
```

- **TS:** `isTreeSpecWire` passes; `lintTreeSpecWire` passes; key is **dropped** after compile/decompile.
- **Python:** `TreeSpec.model_validate` succeeds; key is **not** in the model or `model_dump()`.

### Rejected — invalid known field

```json
{
  "wire_version": true,
  "start_node": "s",
  "nodes": {},
  "transitions": []
}
```

- **TS lint:** error — `wire_version must be an integer when present`
- **Python parse:** `ValueError` — same rule

---

## Tests

- TypeScript: `tests/unknown-fields.test.ts`
- Python: `tests/test_unknown_fields.py`
- Shared fixtures: `tests/fixtures/README.md`

## Multiple-selection prompts (wire version 2, local implementation)

Version 1 and omitted versions retain single-choice behavior. Version 2 adds
`nodes[id].response = {type: "multiple", options: [{id, label}]}`. Each outgoing
choice keeps its stable ID and transition and declares `match: {selected: [option IDs]}`
or `match: {otherwise: true}`. Exact sets are order independent; duplicate IDs,
unknown option IDs, duplicate answer sets, missing rules and anything other than
exactly one fallback produce `invalid_response_rule` graph diagnostics. An explicit
empty answer set is allowed and takes priority over fallback. Unknown or repeated
submitted IDs are rejected rather than routed to fallback.

Compile/decompile and both language models preserve these typed fields. New
multi-select documents must carry version 2; older readers reject that revision.
An explicit `{type: "single"}` response is optional. Hosts must validate submitted
answers against the authoritative document before committing a route; the learner
view only collects answers. Existing session/HTTP integration is separate from
this local authoring/player proof and is not deployed by these changes.

## Automatic display nodes (wire revision 3)

Nodes with `type: "node"` have no learner choices and continue through a required `next` node key. Revision 3 is required so older consumers fail closed. The display text remains in `prompt` for compatibility; authoring UIs may label it Display and edit Markdown. Both languages preserve `next`, validate targets and include automatic links in reachability checks. `resolveAutomaticPath` returns null for invalid/cyclic paths; Python `TreeSpecBuilder.resolve_automatic_path` raises `TreeSpecError`, consistent with its existing navigation API. No elapsed-time or presentation policy is imposed by this contract.


## Constructed JavaScript inputs and exact string identities

The compatibility parser is total even when a constructed JavaScript input cannot
be inspected: it returns an `invalid_root` issue at `tree_spec`. Opaque values
accept dense arrays and plain JSON records (including null-prototype and other
realm records); special object instances, sparse extensions and cyclic/nonfinite
values are rejected without interpreting or serializing host metadata. These JS-only
values do not have equivalent JSON fixtures. Ordinary serialized JSON and legacy
normalization remain unchanged.

Exact response sets compare raw string identities without locale collation, Unicode
normalization or case folding. Distinct IDs remain distinct; reversing the same
set cannot conceal a duplicate rule. Both mirrored response matrices pin this case.
