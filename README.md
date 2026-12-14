# TreeSpec

[![Build](https://github.com/SignalSafeSoftware/tree-spec/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/SignalSafeSoftware/tree-spec/actions/workflows/ci.yml)
[![Quality gate](https://sonarcloud.io/api/project_badges/measure?project=SignalSafeSoftware_tree-spec-ts&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=SignalSafeSoftware_tree-spec-ts)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=SignalSafeSoftware_tree-spec-ts&metric=coverage)](https://sonarcloud.io/summary/new_code?id=SignalSafeSoftware_tree-spec-ts)
[![npm version](https://img.shields.io/npm/v/@signalsafe/tree-spec?logo=npm)](https://www.npmjs.com/package/@signalsafe/tree-spec)
[![npm downloads per month](https://img.shields.io/npm/dm/@signalsafe/tree-spec?label=downloads%2Fmonth)](https://www.npmjs.com/package/@signalsafe/tree-spec)
[![PyPI version](https://img.shields.io/pypi/v/signalsafe-tree-spec?logo=pypi)](https://pypi.org/project/signalsafe-tree-spec/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/SignalSafeSoftware/tree-spec/blob/main/LICENSE)

One repository owns the TreeSpec wire contract in two independently published distributions:

| Folder | Distribution | Public import |
| --- | --- | --- |
| `typescript/` | npm `@signalsafe/tree-spec` | `@signalsafe/tree-spec` |
| `python/` | PyPI `signalsafe-tree-spec` | `tree_spec` |

The root npm package is private and provides workspace commands. npm publishes from
`typescript/`; PyPI publishes from `python/`. Neither archive contains the other language.
Registry names, parser behavior, lint issues, normalization and supported runtimes are preserved.

Read [TypeScript documentation](typescript/README.md), [Python documentation](python/README.md),
[wire compatibility](typescript/docs/compatibility.md), and [release instructions](RELEASING.md).

From the repository root, run `npm ci --ignore-scripts`, `npm run typecheck`,
`npm run lint`, `npm run test:coverage`, `npm run build`, and `npm run smoke:package`.
From `python/`, run `uv sync --frozen --extra dev --no-build --no-install-project`, `uv pip install --no-build-isolation --no-deps -e .`, `PYTHONPATH=src uv run --no-sync pytest`, and `uv run --no-sync python -m build --no-isolation`.
After building both distributions, run `npm run check:distributions` at the root.
`npm run publish:dry-run` checks the TypeScript distribution without publishing.

TypeScript uses `ts-v*` release tags and Python uses `py-v*` tags. Publication requires
explicit authorization and passing the corresponding workflow and shared boundary checks.

## Generated output

`typescript/dist/` contains compiled JavaScript and declarations.
`typescript/artifacts/` contains local npm tarballs (`npm run pack:local`).
`typescript/coverage/` contains TypeScript coverage reports.
`python/dist/` contains the wheel (`.whl`) and source archive (`.tar.gz`)
produced by `uv run --no-sync python -m build --no-isolation` for upload to PyPI.
Python runtime sources live in `python/src/tree_spec/`.
Python caches, build metadata and its virtual environment stay inside `python/`.
All generated output is ignored by Git. Root `node_modules/` and `package-lock.json`
are shared Yarn workspace dependencies and remain at the repository root.
Root `docs/` and `scripts/` own cross-language documentation and checks.

Python 0.4 uses the generic `tree_spec` import namespace. Upgrade all Python
consumers together; the retired product-specific namespace is not provided.

## Prepared coordinated release

This source prepares compatible TypeScript and Python 0.4.7 maintenance releases over the published 0.4.4 baseline. Parsing, strict opt-in authoring validation and opaque extensions retain their current behavior. Source metadata does not imply publication or host adoption. See [current state](docs/current-state-summary.md) and [release gates](RELEASING.md).


## Shared tooling checks

After `npm ci --ignore-scripts`, a frozen Python development installation and normal
builds of both language distributions, `npm run test:tooling` runs the root Python
and Node tooling suites. These are distinct from TypeScript runtime `npm test` and
Python `pytest`. The TypeScript reusable workflow owns the complete cross-language
archive gate. The Python distribution context separately verifies its wheel/sdist,
mirrored fixtures and generated authoring schema; required job names stay stable.

The source map dependency range is resolved by npm's committed lock, not Yarn-only
`resolutions`. No resolved existing dependency was changed when removing that unused
metadata. The TypeScript lint command uses its own development-only Oxlint rules,
and typecheck also compiles all TypeScript tests under the strict test project.

The combined completion job requires fresh, exact-revision Sonar evidence after
both language workflows and full dependency audits pass. It checks all active
findings (including Accepted), hotspot review, overall/new dependency risks and
raw overall/new coverage counts. Missing credentials, skipped trusted analysis or
unavailable inventories fail completion.

TypeScript coverage includes the public examples and reusable npm smoke checker.
Its executable Vitest configuration has a separate native Node coverage contract;
Python runtime and quality tooling retain their separate branch-covered reports.
`sonar-coverage.json` reconciles tracked executable files with those reports. The
two declaration-only TypeScript modules and assertion-only smoke entrypoint are
recorded explicitly; reusable package verification logic remains covered source.
The Python audit exports every frozen registry version and distribution hash,
including development and other-platform artifacts, before the strict audit.

Python build backends are part of the frozen dev lock and the complete dependency
audit. All wheel, sdist and editable builds use the already-installed audited
builder graph with isolation disabled. CI also audits and builds with the
declared minimum setuptools/wheel versions on each supported Python version.
The clean wheel consumer installs only hash-locked production dependencies before
installing the owned wheel with dependency resolution disabled.
