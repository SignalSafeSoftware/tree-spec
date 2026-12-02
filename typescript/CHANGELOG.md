# tree-spec 0.4.7 — 2026-12-02

Add versioned multiple-choice response matching and automatic display-node Next links, with mirrored TypeScript/Python parsing, linting, compilation and fixtures.

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.5] - 2026-11-15

### Changed

- Reconcile reviewed dependency updates without changing TreeSpec parsing, authoring validation or opaque extension preservation.
- Verify the public authoring validator in the packed TypeScript artifact and refresh coordinated ownership and release documentation.

## [0.4.4] - 2026-10-21

### Changed

- Prepare the compatible stable release while preserving installed Step 5 authoring, JSON-key and opaque-extension behavior.
- Retain legacy parser normalization separately from strict opt-in authoring validation; paired fixtures and public declarations remain compatible.
- Use one combined TypeScript/Python quality analysis; both publishers require both complete language suites and the actual combined quality gate.
- Resolve verified quality findings without changing wire issue ordering; document independent tags, real coverage and retired legacy ownership.
- Bound setuptools/wheel build tooling and avoid the yanked Python build 1.5.1 development tool.
- Release preparation only; publication is a separate approved operation.

### Changed

- Fix iterative JSON validation, prototype-like node round-trips and preservation of unknown graph-editor metadata; add parity regressions.
- Share coordinate validation and enforce TypeScript coverage thresholds and Python strict type checks in CI.

- Upgrade vulnerable dependency locks and coordinated test tooling; integrate current Dependabot action updates without changing TreeSpec wire behavior.

- Monitor Python uv dependencies alongside npm/Yarn and Actions; run dependency review through CI on PRs and include high-severity development/unknown-scope vulnerabilities.

- Use `ci.yml` to call independent reusable TypeScript/npm and Python/PyPI workflows in parallel, with separate manual publish flags and coverage artifacts.

- Consolidate Python and TypeScript in one repository, under `python/` and `typescript/`.
- Preserve registry names, public imports and runtime behavior.
- Validate cross-language fixtures and separate distribution contents in CI.
- Use independent `ts-v*` (npm) and `py-v*` (PyPI) releases; reject tags that do not match the selected package version.
- Update build paths, documentation and local artifact commands; remove obsolete monorepo helpers.

## [0.4.2] - 2026-10-09

### Changed

- `parseTreeSpecWire` attaches `node_id` (and `choice_id` where the choice ID is known) to node and choice field issues so editors can anchor them.
- `null` is treated as absent for `wire_version`, `outcome`, `choices`, `options`, `render_hints`, and `_meta`, matching Pydantic `Optional` serialization. Opaque JSON extension values such as `feedback: null` are still preserved.

## [0.4.1] - 2026-09-16

### Changed

- Lower the published runtime requirement to Node.js >=19.0.0.
- Test packed-package behavior on Node 19, 20, 21, 22, 23, and 24, including the Node 19.0.0 minimum. Keep build, coverage, and development tooling on Node 22/24.

## [0.4.0] - 2026-09-08

### Added

- Strict `parseTreeSpecWire` decoding with stable issue codes and JSON paths.
- Generic graph diagnostics for duplicate choices/transitions, invalid targets,
  unreachable nodes, missing choice transitions, and missing terminal paths.

### Compatibility

- Legacy `options` and `__END__` values are normalized as before, and `_meta`,
  render hints, feedback, and other JSON extension buckets remain opaque.

### Changed

- Raise minimum supported Node.js to **>=22.12.0** (`engines.node`); CI matrix tests **22** and **24** only (Node 20 dropped due to GitHub Actions Node 20 deprecation).

### Added

- [docs/compatibility.md](./docs/compatibility.md) — unknown-field behavior vs Python; extension policy under `_meta`.
- Tests: `tests/unknown-fields.test.ts`.

## [0.3.3] - 2026-06-24

### Changed

- Raise minimum supported Node.js to **>=20.19.0** (`engines.node`); CI matrix tests **20.19**, **22**, and **24** (Node 18 dropped).

### Fixed

- `compileTreeSpec` / `decompileTreeSpec` now preserve transition `feedback`, `delta`, and `lessons_triggered`, and choice `feedback`, on round-trip (previously dropped transition feedback).

## [0.3.2] - 2026-06-26

### Changed

- Standardize development on Yarn 1.22.22 (`packageManager`, README dev commands).

### CI

- Publish job uses `yarn publish` with `NODE_AUTH_TOKEN` for npm registry auth.

## [0.3.1] - 2026-06-26

### Added

- `SECURITY.md` and Dependabot configuration.
- `CHANGELOG.md` and standalone release documentation.
- TreeSpec parity fixtures test suite.
- Expanded unit test coverage.
- Package artifact smoke test (`yarn smoke:package`).

### Changed

- Package metadata: `packageManager`, release hygiene (production-readiness Batch 3).
- README: standalone install, boundaries, and security notes (Batch 4).

### CI

- Checks and tests on every PR; Sonar **`scan`** is label-gated on PRs and runs on tag push and manual dispatch (Batch 1).
- Publish only from manual **`main`** dispatch or **`v*`** tags (not PR labels); publish requires **`checks`**, **`tests`**, and **`scan`**.

### Documentation

- Release process documented in [RELEASING.md](../RELEASING.md).

[Unreleased]: https://github.com/SignalSafeSoftware/tree-spec/compare/v0.4.2...HEAD
[0.3.2]: https://github.com/SignalSafeSoftware/tree-spec/releases/tag/v0.3.2
[0.3.1]: https://github.com/SignalSafeSoftware/tree-spec/releases/tag/v0.3.1
