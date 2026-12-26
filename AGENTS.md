# Development rules

## Wire contract

`@signalsafe/tree-spec` owns the TreeSpec wire contract for TypeScript; `signalsafe-tree-spec` (Python, `python/`) owns the same contract for Python. A change to parsing, lint rules, issue codes, issue paths or normalization must land in both, with matching fixtures in `typescript/tests/fixtures` and `python/tests/fixtures`. Update `typescript/docs/compatibility.md` when behavior differs by design. Follow `.codex/skills/treespec-wire-compat/SKILL.md`.

- The package is product-neutral. Scoring dimensions, render-hint namespaces, asset rules and unknown-field strictness belong to the host; expose hooks or return generic issues instead of adding product rules.
- `parseTreeSpecWire` must stay total: never throw on untrusted input, return stable `code` + `path` (and `node_id`/`choice_id` anchors) for every issue.
- Opaque JSON extension buckets (`_meta`, `_ab`, `render_hints`, `feedback`, `delta`, `lessons_triggered`) are preserved, not interpreted.

## Quality gates

Run `npm run typecheck`, `npm run lint`, `npm run test:coverage` (coverage stays at 100%) and `npm run smoke:package` for every change. Run `npm run publish:dry-run` when `package.json`, `files` or exports change. Published runtime support is Node >=19; keep source free of newer runtime APIs.

## Releases

Follow `.codex/skills/ecosystem-release/SKILL.md`. Dependents use caret ranges on 0.x versions, so a minor bump orphans every dependent range: prefer patch bumps for compatible changes and update dependent ranges in the same release plan. Never tag, publish or push without explicit user approval.

## Consolidated repository

TypeScript is built and published from `typescript/`; the root package is a private workspace for shared commands. Python is built and published from `python/`. Preserve registry names. Python 0.4 uses only the `tree_spec` namespace; migrate callers directly. TypeScript npm artifacts must never include Python source; Python wheel/sdist must never include TypeScript/React source. Run both language gates and `npm run check:distributions`. Use `ts-v*` and `py-v*` release tags independently.

<!-- shared-sonar-policy:start -->

## Required Sonar and dependency verification

Before completing package code, configuration or dependency changes, read and
follow the
[shared Sonar code and dependency audit](.codex/skills/sonar-code-audit/SKILL.md).
This is a required completion and merge check, even when CI and the quality
gate pass.

Use fresh evidence for the final revision and inspect code issues, security
hotspots and the separate dependency-risk inventory, including new advisories
against unchanged dependencies. Cover owned languages/manifests and
direct/transitive production/development dependencies. Reconcile repository and
provider inventories. Require zero unresolved actionable findings/risks and 100%
overall/new coverage for eligible owned authored executable code, including
scripts/examples and nested languages. Enforce raw uncovered counts and complete
inventories in CI; a runtime-only report or rounded badge is insufficient. Fix
all in-scope findings or record an evidence-backed, properly reviewed false-positive
or safe disposition; Accepted genuine risk remains incomplete. Explicitly report remaining
risks and unavailable verification. Preserve stronger existing gates and run the
owning package's required checks. A skill instruction or passing gate does not
establish that the actual findings were reviewed.

Enforce the shared OIDC publication policy in required CI and every eligible
publication path. Reject token fallbacks and unexpected/wildcard/obsolete trusted
publishers. Publishing requires a complete reviewed registry inventory no older
than seven days; recorded evidence is not a live registry query. Keep archived
and RuleAtlas repositories excluded and preserve stronger package requirements.
<!-- shared-sonar-policy:end -->

## Generated code

When preparing a commit, reviewing generated files or changing generation or artifact tracking, follow [Generated code hygiene](.codex/skills/generated-code-hygiene/SKILL.md).

## Dependency updates

Follow [Dependency lifecycle management](.codex/skills/dependency-lifecycle-management/SKILL.md) for version selection, support reviews and routine or security patches.
