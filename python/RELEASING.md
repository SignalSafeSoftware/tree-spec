# Python releases from the combined TreeSpec repository

The maintained source is `tree-spec/python`. Read [the repository release guide](../RELEASING.md).
Build Python from this directory. Publish only its wheel/sdist with a `py-v<version>` tag;
the `typescript/` npm release uses `ts-v<version>` independently.

`ci.yml` calls `python.yml` and `typescript.yml` in parallel. Manual CI dispatch
on `main` defaults to checks only; enable `publish_pypi` for Python.
Python publishes only after both language workflows and the combined quality gate pass.

Configure the PyPI trusted publisher for `signalsafe-tree-spec` with GitHub owner
`SignalSafeSoftware`, repository `tree-spec`, workflow filename `ci.yml` and
environment `pypi`. The reusable Python child only runs quality checks.
The read-only top-level `build-pypi` job preserves the frozen build, Twine and
release guards, verifies the checked-out revision and stages only the expected
regular wheel/sdist with matching package name/version from `python/dist/`.

The top-level `publish-pypi` job alone receives Python publishing permission
`id-token: write` and the `pypi` environment. Its two pinned actions download the
producer's exact immutable artifact ID into `release/` with digest mismatches
treated as errors, then upload those distributions using PyPA's short-lived OIDC
credentials and default attestations. Missing IDs fail closed. No project code,
dependency installation or build runs in that privileged job, and it needs no
`PYPI_API_TOKEN` password or credential precheck. npm has a separate connection.

Full workflow reruns use a new SHA/attempt artifact name; publisher-only retries
reuse the original checked producer ID without selecting artifacts by name.

Verify the exact registry connection before an authorized release, then verify
the successful upload and downloaded archive hashes. Workflow permission alone
or a skipped publishing job does not establish registry authentication.
This migration does not authorize a new tag, publication or credential removal.
