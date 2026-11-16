# tree-spec current-state summary

Updated 2026-11-08. This checkpoint verifies local source-manifest versions and documentation ownership. It does not establish registry publication, deployment or a new full-package audit.

## Documentation checkpoint — 2026-11-08

The simulator editor follow-up preserves this package's existing package ownership and source metadata. No implementation or dependency change for this package is introduced by the collection layout, row highlight or Delete-spacing work. See the [ecosystem checkpoint](../../docs/current-state-summary.md) for the current host/candidate boundaries. Tests for this package were not rerun in this documentation-only refresh; historical verification remains dated evidence.

## Current role and source metadata

Consolidated Python/TypeScript TreeSpec wire parsing and graph contracts, independently versioned by language.

| Distribution | Source version | Source authority |
| --- | --- | --- |
| `@signalsafe/tree-spec` | `0.4.4+step5.authoring.jsonkeys.20261018.cf16c4709b6b` | [`typescript/package.json`](../typescript/package.json) |
| `signalsafe-tree-spec` | `0.4.1+step5.authoring.20261018.5d3f2a09ed64` | [`python/pyproject.toml`](../python/pyproject.toml) |

Source versions, installed host versions and staged candidate versions are separate authorities. See the [complete ecosystem inventory](../../docs/package-inventory.md) and [DeliveryPlus consumption summary](../../../DeliveryPlus/docs/ai/signalsafe-packages.md).

## Current integration checkpoint

No implementation, API, dependency, adoption or release change for this package is claimed by the simulator-editor extraction. Only its source metadata and documentation entry points were refreshed here; tests for unrelated packages were not rerun. Current DeliveryPlus local Home/database boundaries are described by the [project context](../../../DeliveryPlus/docs/ai/project-context.md), not by older proposed-tenancy notes.

## Historical inspection record

The preserved material below describes its original dated inspection. Its uses of “current”, version tables, planned tenancy work and test counts are historical; the source snapshot above and current host documentation take precedence. No new verification of those older claims is implied.

Source inspection: 2026-10-15. This records the local source state and a future DeliveryPlus change; it does not certify registry publication, deployed versions or new test execution.

### Current source

Product-neutral TreeSpec wire contract, parsing, graph lint, helpers and mirrored Python/TypeScript semantics.

| Language | Distribution | Source version | Authority |
| --- | --- | --- | --- |
| TypeScript | `@signalsafe/tree-spec` | `0.4.3` | `typescript/package.json` |
| Python | `signalsafe-tree-spec` | `0.4.0` | `python/src/tree_spec/VERSION` |

The root npm workspace is private (`0.0.0`), not another runtime distribution. TypeScript lives in `typescript/`; Python lives in `python/` and imports `tree_spec`. The retired sibling tree-spec-python is recovery source. Wire v1, stable issue codes/paths, generic graph behavior and opaque JSON extensions are shared; hosts own product validation, authorization and storage.

### Planned customer-subdomain impact

No Company model, hostname or database selection belongs in the wire contract. Preserve generic graph/content identifiers and opaque extensions rather than interpreting them as tenancy. DeliveryPlus chooses authorized content by stable key/version and validates it through the unchanged parser. Migrate any remaining `deliveryplus_tree_spec` imports directly to `tree_spec` when adopting Python 0.4; do not introduce aliases.

Status: **No shared tenancy change expected; existing namespace/consumer migrations remain separate work.** This documentation refresh changes no runtime code, API contract, dependency, artifact pin or package version.

The DeliveryPlus [feature plan](../../../DeliveryPlus/docs/features/customer-subdomains.md) owns the proposed direct `company123.deliveryplus.local` login and one database per customer. Company records, trusted host registry, central entitlement definitions and company grants remain administration-only; opaque auth/job tenant identity remains a host security boundary. Portable packages must not recreate Company as a renamed generic entity. The [ecosystem summary](../../../DeliveryPlus/docs/ai/signalsafe-packages.md) maps related packages and the host [architecture handoff](../../../DeliveryPlus/docs/ai/project-context.md) separates current implementation from the target.

### Evidence and next checks

- [`typescript/src/parse.ts`](../typescript/src/parse.ts) (line 214)
- [`python/src/tree_spec/models.py`](../python/src/tree_spec/models.py) (line 193)
- [`python/pyproject.toml`](../python/pyproject.toml) (line 46)
- [`typescript/package.json`](../typescript/package.json) (line 3)

Future wire changes require mirrored fixtures, both language quality gates, isolated packages and check:distributions. This refresh does not rerun the implementation matrix or publish either distribution.

- Registry release state, trusted-publisher setup and every host namespace/artifact pin were not certified by this source inspection.
