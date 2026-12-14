# Combined repository releases

## Current npm publishing: GitHub Actions OIDC

The npm package `@signalsafe/tree-spec` uses trusted publishing from
`SignalSafeSoftware/tree-spec`, workflow `ci.yml`. The connection permits
`npm publish` and staged publishing; separate dist-tag management is not granted.
Publishing jobs use GitHub-hosted runners, Node 24, npm 11.21.2 and scoped
`id-token: write` permission. The npm publisher is a direct job in `ci.yml`.
No `NPM_TOKEN` publishing secret or `npm whoami` precheck is required.

The earlier npm OIDC migration named `0.4.6` and `ts-v0.4.6` as its release
candidate. That historical plan does not authorize another publication or moving
an existing release tag. Future explicitly authorized releases must use their
reviewed current versions and publish only after merging and passing all checks.
Existing quality gates, package smoke checks and approved-archive checks remain
required wherever configured. Python releases and dependency-install credentials
are independent of this npm authentication change.

Verify the GitHub publish job succeeds, npm serves the expected version/archive,
and the package's trusted publisher status becomes validated. A newly saved
connection must publish within npm's two-day validation window. Retain existing
token access until OIDC publishing is verified; disabling token publishing and
removing unused secrets is a separate follow-up. Never log credentials or OIDC tokens.


The private root npm workspace is tooling only. The public npm package
`@signalsafe/tree-spec` is built and published from `typescript/`. The PyPI
package `signalsafe-tree-spec` is built and published from `python/`.
Versions remain independent; public package names and imports are unchanged.

## Validation

Use Node 24 for development. The npm runtime supports Node >=19.0.0;
CI checks packed runtime imports on Node 19–24, including exactly 19.0.0.
From the repository root:

```sh
npm ci --ignore-scripts
npm run lint
npm run typecheck
npm run test:coverage
npm run build
npm run smoke:package
npm run publish:dry-run
(cd python && uv sync --frozen --extra dev --no-build --no-install-project && uv pip install --no-build-isolation --no-deps -e . && uv run --no-sync pytest && uv run --no-sync python -m build --no-isolation)
npm run check:distributions
```

Python CI runs strict types and tests on Python 3.12, 3.13, 3.14 and 3.15, plus lint,
security checks and an isolated wheel smoke test.
Both language fixtures and distribution boundaries must pass before release.

## npm release

Update `typescript/package.json` and `typescript/CHANGELOG.md`. The CI workflow
publishes only after both language quality workflows and the combined Sonar quality
gate succeed. Same-repository PRs run the combined scan; an untrusted fork context
fails complete verification and cannot publish. Use the configured npm trusted publisher and short-lived GitHub Actions OIDC credentials; do not configure a permanent npm publishing token.

An explicitly requested release can use `ts-v<typescript/package.json version>`
or manual CI dispatch on `main` with `publish_npm` enabled. Manual dispatch defaults
to checks only. The publish step runs `npm publish --access public --ignore-scripts`
inside `typescript/`, after building and checking the package.

## Python release

Update `python/src/tree_spec/VERSION` and `python/CHANGELOG.md`. The Python workflow publishes
only for `py-v<python/src/tree_spec/VERSION>` or manual CI dispatch on `main` with `publish_pypi` enabled,
after all required jobs pass. Only the current Python wheel and sdist built under
`python/dist/` are eligible for upload.

Configure the PyPI trusted publisher for `signalsafe-tree-spec` with GitHub owner
`SignalSafeSoftware`, repository `tree-spec`, workflow filename `ci.yml` and
environment `pypi`. The reusable `python.yml` child remains quality-only.
After the combined gate, the read-only `build-pypi` job verifies its checkout
revision and release tag, builds with the frozen tools, runs Twine and stages only
one regular wheel and one regular sdist with the expected package name/version.
It uploads those two files as an immutable artifact bound to this workflow run.

The direct `publish-pypi` job receives narrowly scoped `id-token: write` and the
`pypi` environment. It downloads only the producer's artifact ID into `release/`
with digest mismatches treated as errors, then invokes the pinned PyPA action.
A missing artifact ID fails closed; it cannot select all workflow artifacts.
No project checkout, dependency installation or build runs with the publishing
permission. PyPA uses short-lived OIDC credentials and its default attestations;
no `PYPI_API_TOKEN` publishing secret or credential precheck is required.

The artifact name includes the source SHA and workflow attempt, so a full workflow
rerun creates a distinct immutable artifact. A publisher-only retry reuses the
original checked producer ID rather than discovering artifacts by name.

Workflow configuration and the registry trusted-publisher connection are separate.
Verify the exact registry connection before an authorized release, then record the
successful OIDC upload and downloaded artifact hashes. A skipped publisher does
not verify registry authentication. This OIDC migration does not authorize a
new release, tag or publication, or removal of existing registry credentials.

Repository consolidation does not authorize a release, tag, push or publication.

## Parallel workflow ownership

`ci.yml` is the sole push, pull-request and manual entry point. Its quality-only
`typescript.yml` and `python.yml` reusable children run in parallel and retain all
language checks, runtime compatibility, packed smoke, shared wire fixtures and
distribution boundaries. Children no longer accept the internal `publish` input
or publishing secrets: a child invocation cannot publish before the combined gate.
The root dependency-review job still blocks newly introduced high/critical risks.

After **both** children succeed, one root scan analyzes both languages under
`SignalSafeSoftware_tree-spec-ts`. There is no submission to a separate Python
project. Distinct coverage artifacts include hashes of every authored runtime
source file. Before scanning, CI verifies those bytes against its checkout and
normalizes LCOV/XML filenames to actual repository-root paths. A separate measured
XML report covers CI coverage/distribution tooling and actual schema generation without changing runtime thresholds. Both existing
runtime coverage thresholds remain 100%; scripts and workflows remain visible
to analysis without claiming runtime coverage for infrastructure.

Root publisher jobs require successful TypeScript, Python and combined quality
gate results. A skipped or failed combined gate cannot publish. Public interfaces
are unchanged: manual dispatch on `main` can select either or both `publish_npm`
and `publish_pypi` flags (default false); `ts-v*` selects npm and `py-v*` selects
PyPI. Existing exact tag/version checks remain. Publisher failures remain visible
independently; check registries before retrying a partial release.

The PyPI build retains the `python/` command working directory and `python/dist/`
output boundary. Its separate publisher retains the `pypi` environment and uploads
only the checked artifact contents from `release/` using its own OIDC connection.
npm uses its separate OIDC connection from `typescript/`; both
connections identify the owning `ci.yml` workflow. The former token-based
publishing configuration is historical. Neither authentication migration
authorizes a release; no tags or publication are part of this CI migration.

Dependabot checks GitHub Actions at `/`, the npm workspace at `/` (where
`package-lock.json` lives), and the Python uv project at `/python`, all weekly. Adding
Python monitoring does not change package versions or dependency locks locally.

The internal distribution checker receives the packed npm archive as gzip bytes
on stdin, never as a filesystem argument. `npm run check:distributions` remains the
public command and validates both archives and mirrored wire fixtures. Its npm
CLI is resolved beside the current Node executable without a PATH lookup.

## Verified 0.4.5 maintenance release

The compatible npm and Python 0.4.5 releases were published from reviewed merge commit `dff29cd3ffbdbddb25ab4a1379656a1dcc40db1f`. Immutable `ts-v0.4.5` and `py-v0.4.5` tags each passed the existing complete language/artifact and combined Sonar gates before their selected publisher ran. See [the release verification record](docs/release-2026-11-15.md) for workflow and artifact receipts.

Future releases retain the same approval, exact version/tag checks and quality gates. Normal dependent locks and host adoption follow downloaded registry payload verification; source labels and local package overrides do not establish adoption.
