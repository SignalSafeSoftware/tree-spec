# Python releases from the combined TreeSpec repository

The maintained source is `tree-spec/python`. Read [the repository release guide](../RELEASING.md).
Build Python from this directory. Publish only its wheel/sdist with a `py-v<version>` tag;
the `typescript/` npm release uses `ts-v<version>` independently.

`ci.yml` calls `python.yml` and `typescript.yml` in parallel. Manual CI dispatch
on `main` defaults to checks only; enable `publish_pypi` for Python.
Python publishes only after both language workflows and the combined quality gate pass.

Configure a package-scoped `PYPI_API_TOKEN` repository or `pypi` environment secret.
The current root publisher uses that token and disables publisher attestations.
This records this repository's authentication policy, not a general limitation of
PyPI or reusable workflows. Preserve the configured environment and credential
scope; do not replace it with npm's separate OIDC policy.
No credential was created and no publication has been performed.
