# Development rules

## Wire contract

`@signalsafe/tree-spec` owns the TreeSpec wire contract for TypeScript; `signalsafe-tree-spec` (Python, `python/`) owns the same contract for Python. A change to parsing, lint rules, issue codes, issue paths or normalization must land in both, with matching fixtures in `typescript/tests/fixtures` and `python/tests/fixtures`. Update `typescript/docs/compatibility.md` when behavior differs by design. Follow `$treespec-wire-compat`.

- The package is product-neutral. Scoring dimensions, render-hint namespaces, asset rules and unknown-field strictness belong to the host; expose hooks or return generic issues instead of adding product rules.
- `parseTreeSpecWire` must stay total: never throw on untrusted input, return stable `code` + `path` (and `node_id`/`choice_id` anchors) for every issue.
- Opaque JSON extension buckets (`_meta`, `_ab`, `render_hints`, `feedback`, `delta`, `lessons_triggered`) are preserved, not interpreted.

## Quality gates

Run `npm run typecheck`, `npm run lint`, `npm run test:coverage` (coverage stays at 100%) and `npm run smoke:package` for every change. Run `npm run publish:dry-run` when `package.json`, `files` or exports change. Published runtime support is Node >=19; keep source free of newer runtime APIs.

## Releases

Follow `$ecosystem-release`. Check actual consumer ranges before a minor change on 0.x. Coordinate incompatible ranges with their owners and preserve compatible pins. Never tag, publish or push without explicit user approval.

## Consolidated repository

TypeScript is built and published from `typescript/`; the root package is a private workspace for shared commands. Python is built and published from `python/`. Preserve registry names. Python 0.4 uses only the `tree_spec` namespace; migrate callers directly. TypeScript npm artifacts must never include Python source; Python wheel/sdist must never include TypeScript/React source. Run both language gates and `npm run check:distributions`. Use `ts-v*` and `py-v*` release tags independently.

## Generated code

When preparing a commit, reviewing generated files or changing generation or artifact tracking, follow [Generated code hygiene](.codex/skills/generated-code-hygiene/SKILL.md).

## Dependency versions and repository health

- For version selection, upgrade timing and end-of-support reviews, follow [Dependency lifecycle management](.codex/skills/dependency-lifecycle-management/SKILL.md).
- For GitHub health reviews, CI authentication failures and release credential checks, follow [GitHub repository health](.codex/skills/github-repository-health/SKILL.md). Check credential expiration and report unknowns without exposing secrets.
