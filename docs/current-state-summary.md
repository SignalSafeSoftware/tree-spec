# Current TreeSpec source and release evidence

Source metadata identifies TypeScript and Python `0.4.7`; the private root workspace
has version `0.0.0`. These are source identities, not a new registry publication
receipt. Consult the existing dated receipts below for their exact released
versions, and [RELEASING.md](../RELEASING.md) for the current npm OIDC and separate
Python token publication procedures. Do not reseal, retag or reinterpret old
artifacts as evidence for the current source.

The evaluation implementation preserves both public package names, wire
normalization and opaque data ownership. Exact answer identity and feedback patch
validity now have explicit mirrored/regression coverage. TypeScript static lint,
strict test compilation and meaningful installed consumers are independent gates.
One full distribution archive gate and one narrower Python/schema gate preserve
the required context names without rebuilding both languages in both jobs.

## Historical release and state record

The previous snapshot below is retained for context; its version and publication
status statements apply to that earlier snapshot.

### Current TreeSpec source — 2026-11-15

The published TypeScript and Python version is **0.4.5**, a compatible maintenance release over **0.4.4** with reviewed Vitest/Vite, Ruff and Pydantic lock updates. The existing parsing, opt-in strict authoring validation, graph diagnostics, ordered issues and opaque JSON extension behavior remain unchanged. [Verified registry artifacts and publisher runs](release-2026-11-15.md) establish publication; host adoption remains separately verified.

The maintained namespaces are `@signalsafe/tree-spec` and `tree_spec`. The separate `tree-spec-python` repository and former product-specific Python namespace are retired; neither is an alternate publisher. Application-owned simulator, lesson and adventure state remains outside this package.

Packed TypeScript smoke checks now exercise the existing public `validateAuthoringDocument` export alongside parser, lint and compiler exports. The actual TypeScript and Python examples, paired fixtures, strict types and runtime coverage gates remain part of release validation.

One root workflow runs both language suites, verifies coverage provenance and waits for one combined Sonar quality gate. Both registry publishers require both language suites and that gate. Independent immutable `ts-v*` and `py-v*` tags select their corresponding distribution; see [release instructions](../RELEASING.md). Host adoption follows verified registry artifacts and normal lockfile updates.

Original uncommitted ecosystem work was backed up before reconciliation. Current upstream refactors, additional negative tests, normal dependency resolution and stronger combined release gates were preserved. No compatibility alias, new domain dependency or wire-format change is introduced by this maintenance release.
