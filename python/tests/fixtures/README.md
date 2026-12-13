# TreeSpec parity fixtures

The JSON files in both language fixture directories are byte-identical and checked
by the distribution gate. Add each wire rule to both copies; keep fixtures as
independent expected outcomes rather than deriving expectations from validators.

## Validation owners

- Strict `parseTreeSpecWire` and `lintTreeSpecGraph` enforce shape plus graph readiness.
- Legacy `lintTreeSpecWire` preserves its documented compatibility behavior; it is
  not the strict parser. Some permissive legacy cases intentionally differ.
- Python `TreeSpec` validates model shape; `lint_tree_spec(TreeSpecBuilder)` checks
  graph rules. Shape failures and graph diagnostics are separate contracts.
- `authoring-cases.json` pins strict, non-normalizing authoring acceptance.
- `multiple-response-cases.json` pins exact semantic paths, including duplicate
  Unicode answer identities in reversed order. `multiple-response-valid.json` and
  `automatic-node-valid.json` exercise revisions 2 and 3.

## Fixture groups

Minimal/moderate/implicit-version documents and `valid-prototype-node.json` are
valid compatibility examples. Invalid version, terminal-outcome, missing target,
missing transition, unreachable and duplicate transition files cover their named
rules. `invalid-inherited-node.json` checks that undeclared identifiers are not
mistaken for inherited object properties in JavaScript.

The current missing-reference codes are `transition_target_not_found`,
`missing_choice_transition`, `unreachable_node` and `duplicate_transition_source`.
Strict TS graph checks enforce those rules; old references to universal linter gaps
must not be read as gaps in the strict parser/graph API.

See [the compatibility guide](../../docs/compatibility.md) for unknown fields,
normalization, compile/decompile projection and intentional language differences.
