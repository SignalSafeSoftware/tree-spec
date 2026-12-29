# tree-spec · Engineering review backlog

18 December 2026 · [Scanned revision `804a1aa301c0`](https://github.com/SignalSafeSoftware/tree-spec/commit/804a1aa301c09b88db00cc7ee6cdd4aa60dc7604) · `main`

## How to review

Start with the highest severity below. This snapshot has 10 review items, 29 grouped job diagnostics and no GitHub Code Quality inventory. See the scope decision below.

Check the linked evidence at the scanned revision before comparing current behavior. Each nested job checkbox covers repeated log lines in that job and step. Repetition does not establish multiple defects. Confidence is high that the recorded messages occurred. Impact remains a hypothesis until the suggested validation is complete.

Check a box only after recording the reviewer, date, decision and supporting link under the item. Keep deferred work unchecked with a reason and a review trigger. Retain existing warnings, thresholds and security controls during verification.

## Review order

- [Medium · 1](#medium-priority)
- [Low · 9](#low-priority)

## Medium priority

### PY-PATH · Verify Python extraction after the dynload warning

- [ ] **Medium · Review** — CodeQL reported “Failed to find dynload path”. Python 3 extraction continued. The warning alone cannot establish whether any import or file was missed.
- **Review** — Check the extractor version, interpreter search path and indexed project files. Compare source roots with the analysis inventory. If this is a hosted runner issue, record the runner image and upstream tracking link.
- **Verify** — Show a completed Python analysis for the same source roots and evidence that expected files were extracted. Keep the warning visible while an upstream fix is pending.

- [ ] `PY-PATH-01` · [Analyze (python) · 155492248915](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397820446/job/155492248915) · `github/codeql-action/analyze` · 5 lines

## Low priority

### CA-BUNDLE · Check the Dependabot certificate rehash notice

- [ ] **Low · Review** — The updater skipped a combined CA file during rehash. A combined bundle can contain multiple certificates.
- **Review** — Inspect the same job for registry TLS failures and confirm the update or dependency graph completed. Never disable certificate validation.
- **Verify** — Record the job result and either confirm normal bundle behavior or track the failing registry and runner.

- [ ] `CA-BUNDLE-01` · [update-uv-graph · 155492263160](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397825259/job/155492263160) · `github/dependabot-action` · 1 line

### CACHE · Check competing cache writers

- [ ] **Low · Review** — Multiple jobs tried to reserve the same cache key. This may cost time even when all builds succeed.
- **Review** — Check keys, matrix dimensions, cache hits and which job ultimately wrote the cache. Change ownership only if a missing or stale cache is demonstrated.
- **Verify** — Compare a cold run and a warm run. Verify dependency integrity and unchanged test coverage.

- [ ] `CACHE-01` · [Python _ PyPI _ Audited builder (3.13, locked) · 155492247370](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247370) · `Cache save` · 1 line
- [ ] `CACHE-02` · [Python _ PyPI _ Audited builder (3.15, locked) · 155492247360](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247360) · `Cache save` · 1 line
- [ ] `CACHE-03` · [Python _ PyPI _ Checks (Python 3.15) · 155492247372](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247372) · `Cache save` · 1 line
- [ ] `CACHE-04` · [TypeScript _ npm _ Both distribution contents and wire fixtures · 155492246603](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492246603) · `Cache save` · 1 line

### CALL-PYTHON · Reconcile the TreeSpec Python reusable workflow

- [ ] **Low · Evidence review** — [`.github/workflows/python.yml`](https://github.com/SignalSafeSoftware/tree-spec/blob/804a1aa301c09b88db00cc7ee6cdd4aa60dc7604/.github/workflows/python.yml) uses `workflow_call`. There was no standalone run, which is normal for a reusable workflow.
- **Review** — Inspect the input matrix, conditions and nested jobs in [CI · 50397822468](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468).
- **Verify** — Map each required runtime to a completed job or an explicit skip. Do not introduce a second workflow solely to create a standalone run.

### CALL-TYPESCRIPT · Reconcile the TreeSpec Typescript reusable workflow

- [ ] **Low · Evidence review** — [`.github/workflows/typescript.yml`](https://github.com/SignalSafeSoftware/tree-spec/blob/804a1aa301c09b88db00cc7ee6cdd4aa60dc7604/.github/workflows/typescript.yml) uses `workflow_call`. There was no standalone run, which is normal for a reusable workflow.
- **Review** — Inspect the input matrix, conditions and nested jobs in [CI · 50397822468](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468).
- **Verify** — Map each required runtime to a completed job or an explicit skip. Do not introduce a second workflow solely to create a standalone run.

### PY-PROBE · Classify the Python 2 discovery message

- [ ] **Low · Review** — The discovery probe failed to find Python 2 before the scanner continued with Python 3. This can be normal on current runners.
- **Review** — Confirm this is an optional probe and that no repository task requires Python 2. Do not reinstall an obsolete interpreter.
- **Verify** — Link the successful Python 3 extraction and record the probe as expected if coverage is intact.

- [ ] `PY-PROBE-01` · [Analyze (python) · 155492248915](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397820446/job/155492248915) · `github/codeql-action/analyze` · 1 line

### PY-VERSION · Confirm the Python version used by CodeQL

- [ ] **Low · Review** — The discovery step selected Python 3 by default. Its minor version can differ from the package test runtime.
- **Review** — Compare the logged interpreter with the supported Python versions and syntax in the scanned files.
- **Verify** — Record the selected interpreter and confirm that extraction had no unsupported syntax or missing files.

- [ ] `PY-VERSION-01` · [Analyze (python) · 155492248915](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397820446/job/155492248915) · `github/codeql-action/analyze` · 1 line

### QUALITY-SCOPE · Record the Code Quality coverage decision

- [ ] **Low · Decision pending** — GitHub Code Quality was off at the time of the scan. There is no finding count for this service. CodeQL security checks have a separate scope.
- **Review** — Consider the coverage already supplied by lint, tests and Sonar. Review cost and owner approval before changing settings.
- **Verify** — Document the decision and compensating checks, or link a complete first inventory if later enabled.

### SIGNATURE · Verify the scanner signing key

- [ ] **Low · Review** — GPG reported a locally uncertified signing key during scanner installation. An uncertified trust chain alone does not establish a bad signature.
- **Review** — Check the action revision, the successful signature result and the fingerprint against the publisher’s documented key. Keep the signature check enabled.
- **Verify** — Record the verified signer and action revision. Escalate a mismatch or a failed signature before running the scanner again.

- [ ] `SIGNATURE-01` · [Combined TreeSpec quality gate · 155493714920](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155493714920) · `SonarSource/sonarqube-scan-action` · 1 line

### UV · Make uv selection reproducible

- [ ] **Low · Review** — The setup action could not infer a version and fell back to latest. A runner refresh can change the installer between otherwise identical runs.
- **Review** — Check the working directory and current project policy for uv. Prefer an existing supported version declaration over adding a second pin.
- **Verify** — Record the resolved version and confirm a clean locked install and the same validation jobs.

- [ ] `UV-01` · [Full dependency advisory audit · 155492246655](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492246655) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-02` · [Python _ PyPI _ Audited builder (3.12, locked) · 155492247367](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247367) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-03` · [Python _ PyPI _ Audited builder (3.12, minimum) · 155492247595](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247595) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-04` · [Python _ PyPI _ Audited builder (3.13, locked) · 155492247370](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247370) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-05` · [Python _ PyPI _ Audited builder (3.13, minimum) · 155492247458](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247458) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-06` · [Python _ PyPI _ Audited builder (3.14, locked) · 155492247527](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247527) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-07` · [Python _ PyPI _ Audited builder (3.14, minimum) · 155492247353](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247353) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-08` · [Python _ PyPI _ Audited builder (3.15, locked) · 155492247360](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247360) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-09` · [Python _ PyPI _ Audited builder (3.15, minimum) · 155492247315](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247315) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-10` · [Python _ PyPI _ Checks (Python 3.12) · 155492247187](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247187) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-11` · [Python _ PyPI _ Checks (Python 3.13) · 155492247604](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247604) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-12` · [Python _ PyPI _ Checks (Python 3.14) · 155492247260](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247260) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-13` · [Python _ PyPI _ Checks (Python 3.15) · 155492247372](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247372) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-14` · [Python _ PyPI _ Cross-language contract and artifact boundaries · 155492247061](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247061) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-15` · [Python _ PyPI _ Smoke package · 155493404837](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155493404837) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-16` · [Python _ PyPI _ Tests (Python 3.12) · 155492247155](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247155) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-17` · [Python _ PyPI _ Tests (Python 3.13) · 155492247125](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247125) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-18` · [Python _ PyPI _ Tests (Python 3.14) · 155492247210](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247210) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-19` · [Python _ PyPI _ Tests (Python 3.15) · 155492247173](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492247173) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-20` · [TypeScript _ npm _ Both distribution contents and wire fixtures · 155492246603](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468/job/155492246603) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line

## Evidence and limits

The scan recorded 3 successful runs at this revision. Failing open PRs numbered 0. GitHub reported 0 open Dependabot security alerts. Job links may require repository access. A successful workflow can contain retries, scanner errors or intentionally skipped checks.

[SonarCloud evidence](https://github.com/SignalSafeSoftware/tree-spec/actions/runs/50397822468) for `SignalSafeSoftware_tree-spec-ts` matched the scanned branch and commit. The gate passed with 2859 measured lines and 1457 conditions. The report showed zero uncovered lines or conditions, zero code issues and zero security hotspots. Dependency dispositions included 26 fixed and 4 marked safe. These results apply to the analyzed scope only.

## Review record

| Item ID | Reviewer and date | Decision or next review trigger | Evidence |
| --- | --- | --- | --- |
| | | | |
