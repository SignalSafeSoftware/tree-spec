# Dependency risk review

Reviewed on 2026-12-13 for `@signalsafe/tree-spec` and
`signalsafe-tree-spec` 0.4.7.

## Security patch

`python/uv.lock` updates `docutils` from 0.23 to 0.23.1, preserving the
other 50 locked packages and lockfile format. This addresses
CVE-2026-144963, CVE-2026-144965 and CVE-2026-144966. The dependency path is
the optional development extra: `twine -> readme-renderer -> docutils`.
See the [patched release](https://pypi.org/project/docutils/0.23.1/) and
[upstream advisory](https://github.com/advisories/GHSA-7284-627f-6q4p).

## Repository-specific reviews

| Finding | Evidence and decision |
| --- | --- |
| PyYAML 6.0.4, CVE-2026-142207 | PyPI and Sonar report no patched release. The only locked parent is Bandit, in the optional `dev` extra. CI invokes `bandit -r src scripts -q` without a YAML configuration. Bandit's default configuration path does not call `yaml.safe_load`; that call is gated on an explicit non-TOML configuration file. TreeSpec's runtime and scripts contain no YAML-loading calls. Review as Safe for this usage. |
| picomatch 4.0.7, CVE-2026-138148 | The npm registry has no newer release. The dependency is brought in by Vite, Vitest and tinyglobby for development. TreeSpec has no runtime npm dependencies or picomatch imports. Its runtime APIs do not use glob deny patterns to authorize file access or disclose resources. Development discovery patterns are repository configuration. Review as Safe for this usage. |
| picomatch 4.0.7, CVE-2026-112366 | [GitHub withdrew GHSA-fc5q-39xc-vjpf](https://github.com/advisories/GHSA-fc5q-39xc-vjpf) on 2026-11-18 because it is not a security issue. Review as Safe on that basis. |

The Python wheel's non-extra runtime requirement is only `pydantic>=2.11.3,<3`.
The production npm dependency graph contains only the TreeSpec workspace.
Package checks verify that development dependencies are not bundled into the
published artifacts. Sonar labels PyYAML as runtime from `python/uv.lock`, but
the lock graph, optional-extra declaration and wheel metadata establish its
development-only role here.

These decisions apply to the current TreeSpec usage. Reopen the relevant
finding if YAML input or YAML configuration becomes externally controlled,
picomatch enters the runtime graph or an access-control path, or the withdrawn
advisory is reinstated. Recheck the
[PyYAML issue](https://github.com/yaml/pyyaml/issues/1031) and
[picomatch issue](https://github.com/micromatch/picomatch/issues/281) when
refreshing development dependencies, and take supported security patches when
they become available.

All dependency scanning, security checks and 100% coverage gates remain enabled.
