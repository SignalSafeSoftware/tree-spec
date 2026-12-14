# Python releases from the combined TreeSpec repository

The maintained source is `tree-spec/python`. Read [the repository release guide](../RELEASING.md).
Build Python from this directory. Publish only its wheel/sdist with a `py-v<version>` tag;
the `typescript/` npm release uses `ts-v<version>` independently.

`ci.yml` calls `python.yml` and `typescript.yml` in parallel. Manual CI dispatch
on `main` defaults to checks only; enable `publish_pypi` for Python.
Python publishes only after both language workflows and the combined quality gate pass.

Configure the PyPI trusted publisher for `signalsafe-tree-spec` with GitHub owner
`SignalSafeSoftware`, repository `tree-spec`, workflow filename `ci.yml` and
environment `pypi`. The top-level `publish-pypi` job receives `id-token: write`;
the reusable Python child only checks and builds the package. The maintained PyPA
publish action obtains short-lived OIDC credentials and generates its default
attestations. It uploads only `python/dist/`, without a `PYPI_API_TOKEN` password
or credential precheck. npm has a separate trusted-publisher connection.

Verify the exact registry connection before an authorized release, then verify
the successful upload and downloaded archive hashes. Workflow permission alone
or a skipped publishing job does not establish registry authentication.
This migration does not authorize a new tag, publication or credential removal.
