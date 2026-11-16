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

## Additive complete authoring contract (unreleased)

`TreeSpecAuthoringDocument` / `validate_authoring_document` /
`authoring_json_schema` in Python and `validateAuthoringDocument` in TypeScript
are an **opt-in** stricter write boundary. Existing `TreeSpec`,
`TreeSpecBuilder`, `parseTreeSpecWire`, compile and lint behavior is unchanged.
The TypeScript runtime consumes a checked-in schema generated from the Python
Pydantic authority; regenerate with:

```sh
PYTHONPATH=python/src python python/scripts/export_authoring_schema.py typescript/src/authoringSchema.ts
```

The Python authoring tests run the generator in `--check` mode, so unsupported
schema keywords or stale generated output fail the gate. The generated schema
is the structural authority; TypeScript does not maintain another field-rule
list. Python exposes native Pydantic ValidationError diagnostics, while the
TypeScript result uses existing `invalid_field_type` / `invalid_field_value`
issues with paths starting `tree_spec`. These diagnostic envelopes intentionally
differ; mirrored fixtures pin identical JSON acceptance and exact value
preservation, rather than Pydantic's internal union error names/messages.

Core root, node, choice and transition objects reject extra keys. Root requires
`start_node`, `nodes`, `transitions`; nodes require `type`, `prompt`, `choices`;
choices require `id`, `label`; transitions require the two-string `from` array
and `to`. Optional keys stay absent and explicit null is accepted only where
the declared opaque JSON value permits it. No default keys, trimming,
`options` alias migration, `ab` alias migration or terminal-ID conversion is
performed. A `to` string equal to `__END__` is preserved verbatim; graph semantics
and any legacy-to-current conversion are separate, explicit operations.
Empty prompts/choices, missing targets and other unfinished *semantic* graphs
may pass structure; run appropriate graph lint before publication/execution.
This API does not represent missing required structural draft fields such as `{}`.

Opaque `_ab`, feedback, delta and lessons_triggered values remain arbitrary JSON;
`_meta` and render_hints are JSON objects with arbitrary string keys. No score,
asset, simulator, feedback or metadata namespace is interpreted here. Hosts own
those extension refinements, authorization and resource limits. Opaque numbers
are finite and within `±MAX_AUTHORING_JSON_NUMBER` (`2^53 - 1`) to preserve
interoperability with JavaScript; numeric strings and full-width ID strings stay
strings. Bounds appear in exported schema and both validators reject overflow.
Booleans remain booleans and are not coerced into numbers. Core wire_version,
when present, must be integer 1. Python rejects an explicit Python/decoded-JSON
float 1.0 for that integer field; JavaScript cannot distinguish numeric spellings
1 and 1.0 after parsing. This representational difference is intentional; neither
API converts authored strings/booleans to integers. String bounds count Unicode
code points in both validators. Nonfinite/cyclic/non-JSON extensions are rejected.

Validation is non-mutating. It is not a serialization/canonical-hash algorithm,
resource quota, imported-document migration, or proof of graph/product readiness.
Legacy runtime parsing and its prior opaque compatibility remain available.


The TypeScript unknown-input validator additionally rejects symbol-keyed data and
non-enumerable object properties, including required fields that would disappear
during JSON serialization. Arrays reject sparse slots and extra own properties;
their intrinsic length and non-enumerable numeric elements remain allowed because
JSON serializes indexed elements regardless of enumerability. Throwing descriptors
or proxies produce a validation failure, not an exception. These are JavaScript-only
representability checks, not extra JSON/Python wire rules; no Python schema change
or legacy parser change is made.
