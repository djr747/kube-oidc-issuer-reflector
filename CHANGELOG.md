# Changelog

All notable changes to this project will be documented in this file.

## [1.2.4] - 2026-12-22

### Changed

- Refreshed the runtime dependency tree to current upstream releases — `urllib3` 2.8.1, `multidict` 7.3.0, and `PyYAML` 6.0.5 — in the regenerated `pylock.toml`; `pip-audit` reports no known vulnerabilities in the refreshed tree.
- Updated the development tooling to current compatible releases — `ruff` 0.17.8, `mypy` 2.5.0, `tox` 4.71.1, `types-PyYAML` 6.0.12.20261220, and the `PyYAML` pin 6.0.5 — superseding the individual Dependabot version pull requests.
- Updated the CodeQL actions to 4.39.7 and the SonarQube scan action to 9.0.

## [1.2.3] - 2026-12-11

### Changed

- The `release-readiness` check on pull requests targeting `main` now runs only when the pull request changes the application version: pull requests that do not bump the version are not releases and pass through without validation, so CI-only changes no longer need a version stamp to merge.
- The release Snyk container scan now passes `--org=djr747`, pinning its results to the `djr747` organization — the organization the `SNYK_TOKEN` belongs to — mirroring the dependency scan and the security workflow.
- Refreshed the lock file for `idna` 3.22, keeping the runtime dependency tree at the current upstream release.

## [1.2.2] - 2026-12-09

### Added

- `pylock.toml`, a PEP 751 lock file, is now the single committed source of truth for the resolved runtime dependency tree (exact versions plus a SHA-256 hash per wheel). It is generated from `pyproject.toml` and installed with `--require-hashes`.
- A `lock-freshness` CI job that regenerates the lock and fails the build when `pylock.toml` is out of sync with `pyproject.toml`.
- A `release-readiness` CI job that runs the `prepare-release` input validation — SemVer version, unique non-empty CHANGELOG section, and no existing `vX.Y.Z` tag — on pull requests targeting `main`, so release failures surface before merge instead of on the post-merge push.
- Documentation in [Development](docs/DEVELOPMENT.md#dependency-lock-pylocktoml) describing how to regenerate and verify the lock file.

### Fixed

- Updated `multidict` to 7.2.1, which remains free of CVE-2026-104874 (reference leak in items-view union/subtraction reachable through the `kubernetes` client's `aiohttp` dependency).
- Updated `certifi` to 2026.11.20, `oauthlib` to 4.0.1, `pyasn1` to 0.6.5, and `setuptools` to 84.2.1, clearing the remaining open advisories: GHSA-6q48-6c7w-9gw2 and PYSEC-2026-4320 (`certifi`), GHSA-3jp2-3mrg-2vxc (`oauthlib`), GHSA-2qm8-x737-gmw5, GHSA-9m75-vc3g-4x39, GHSA-fm9c-5rcf-2q5p, and GHSA-mm57-4v3p-rchx (`pyasn1`), and GHSA-xmj3-9gf7-h52w (`setuptools`).
- The Snyk dependency scan now passes `--remote-repo-url` for the public repository remote, so Snyk associates the CLI manifest test with the repository and counts it as an Open Source manifest test (unlimited) instead of a Private manifest test (quota).
- Both Snyk CLI scans (dependency and container) now pass `--org=djr747`, pinning their results to the `djr747` organization — the organization the `SNYK_TOKEN` belongs to.

### Changed

- Use `pyproject.toml` as the single dependency manifest: local development, CI, and the security audit install from it, while the Docker build installs from the lock file generated from it (`pylock.toml`, with `--require-hashes`).
- The container base image moved from Chainguard to a Docker Hardened Image (`dhi.io/python:3.14-debian13`), and the container vulnerability scan moved from Trivy to Snyk.
- Updated the development and CI tooling to current compatible releases, including `tox`, Semgrep, Helm, kubeconform, GitHub artifact actions, CodeQL, the Kind action, and the SBOM action.
- Runtime files (`/app`, `/usr/lib/python3/dist-packages`) are now root-owned in the image so the application user (UID 65532) cannot modify its own code or dependencies.
- Removed the SonarCloud lock-file and hardcoded-credential exemptions that the new lock file and the test-suite cleanup no longer require; only the test-only hardcoded-IP and insecure-HTTP exemptions remain.
- Consolidated the runtime and development dependency tree to current compatible releases — including `kubernetes` 37.0.3, `gunicorn` 27.0.1, `pydantic` 2.14.4, `python-dateutil` 4.0.0, `wtforms` 3.3.2, and the `pytest`/`ruff`/`mypy`/`tox` tooling — superseding the individual Dependabot version pull requests. `pip-audit` reports no known vulnerabilities in the regenerated lock.
- The release Snyk container scan now normalizes its SARIF with the shared `scripts/normalize_sarif.py`, uploads JSON and SARIF diagnostics as build artifacts, and enforces the HIGH/CRITICAL release gate in a dedicated step, so a release-blocking finding fails with an explicit, diagnosable message.
- The security workflow's Snyk container scan now normalizes its SARIF with the shared `scripts/normalize_sarif.py`, the same normalizer used by the release scan.
- The security workflow's Python dependency gate is now fix-aware: the `dependencies` job's `pip-audit` run becomes a report-only secondary signal (JSON and Markdown artifacts plus a job summary, covering the full `.[dev]` tooling set), and a new `snyk-deps` job scans the runtime lock (`pylock.toml`, converted to exact pins by `scripts/pylock_to_requirements.py` for the Snyk manifest, and installed from the lock with `--require-hashes` — the same enforcement as the Docker build — so Snyk resolves against the exact reviewed tree), blocking only HIGH/CRITICAL findings that have a published fix — the same policy as the container gate. Unfixable HIGH/CRITICAL findings are listed in the job summary and require a documented exception. Scope change authorized 2026-12-09; review 2027-06-09.
- The Security workflow now deduplicates push-event runs: a `check-open-pr` gate skips the scan jobs when an open pull request already covers the pushed branch, and the pull-request-side run carries the full matrix. Scheduled and `main`-push runs are unaffected.
- The container scan now generates SPDX and CycloneDX SBOMs with Syft before the Snyk gate and uploads them as the `sbom-reports` artifact (90-day retention), so a failing gate still leaves evidence to investigate.
- The `semgrep` job now also runs Bandit (report-only; JSON and TXT artifacts) alongside the blocking Semgrep scan, pinned to `bandit[toml]==1.9.4` — the latest stable and the first series with Python 3.14 support.
- The `snyk-deps` job now skips Dependabot-actor runs (those pull requests touch only `pyproject.toml` and can never pass the lock-sync gate) and runs `snyk monitor` on pushes to `main` to track the dependency project over time, with the same `--org` and `--remote-repo-url` attribution as the test scan.
- A `security-summary` job now reports that the security matrix completed, after every scan job.

## [1.2.1] - 2026-10-02

### Fixed

- Updated OAuthLib to 4.0.0 to fix CVE-2026-49265.
- Updated Werkzeug to 3.1.9 to fix GHSA-g6x2-hccm-hh4m.

### Changed

- Updated the CodeQL actions to 4.38.2 and the SonarQube scan action to 8.2.2.

## [1.2.0] - 2026-09-25

### Added

- Added a Helm chart with configurable application settings, runtime tuning, and optional Ingress and Gateway API routes.
- Added release automation to publish the version-matched Helm chart as a GHCR OCI package and attach its archive to each GitHub Release.
- Cached validated OIDC discovery and JWKS documents per worker, with bounded stale-if-error fallback and retry backoff during Kubernetes API failures or throttling.
- Added examples showing how to deploy with Helm and authenticate Kubernetes workloads to a private API or Vault.

### Fixed

- Reject non-finite Kubernetes request timeout values so API calls retain a bounded timeout.

## [1.1.2] - 2026-09-22

### Changed

- Use Chainguard's public floating `latest` and `latest-dev` tags so scheduled rebuilds can pick up base-image updates without digest changes.
- Use static route paths in debug request logs instead of logging request-derived values, preventing log injection.

## [1.1.1] - 2026-09-20

### Changed

- Updated `docker/login-action` to 4.6.0 across release and scheduled rebuild workflows.
- Updated all CodeQL actions to 4.38.0 as one synchronized set.

### Fixed

- Validated the matching changelog section before publishing any image tags and limited generated GitHub release notes to that version.
- Added complete unit coverage for release-note extraction, including missing, duplicate, and empty sections.

## [1.1.0] - 2026-09-20

### Changed

- Added bounded Kubernetes API requests and minimum schema validation for discovery and JWKS responses.
- Made access logging and application rate limiting consistently use the external caller at the start of the edge-normalized `X-Forwarded-For` chain.
- Documented the ingress/WAF header-normalization boundary and multi-hop caller selection.
- Raised enforced branch coverage to 100% and added single-hop, multi-hop, malformed-header, IPv4, and IPv6 caller tests.
- Removed coverage exclusion pragmas; the 100% gate now measures every application statement and branch.
- Separated edge routing from the workload and added controller-neutral Ingress and Gateway API options.
- Updated maintained Python dependencies and removed the unused CSRF extension.
- Hardened rolling updates with a PodDisruptionBudget and a versioned deployment image.
- Updated CI security tooling and made optional SonarQube Cloud analysis conditional on its secret.
- Reconciled deployment, proxy identity, Gateway API, Ingress, cert-manager, workflow, and release documentation with the implemented behavior and current upstream guidance.

### Fixed

- Removed ineffective namespaced RBAC rules for Kubernetes non-resource discovery URLs.
- Closed Kubernetes API clients after each request and stopped swallowing kubeconfig errors.
- Repaired the release workflow startup failure and replaced the unchecked Cosign download.
- Corrected the nightly Python-version comparison and synchronized all version-specific configuration.
- Prevented debug logs from recording all request headers.
- Made access-log `remote_ip` use the external caller while retaining the raw forwarded chain separately.
- Removed Gunicorn's wildcard trust for forwarding metadata from arbitrary peers.
- Fixed non-root container builds against current Chainguard Python images.
- Fixed Kind integration deployment by removing a multi-resource server dry run that could not persist its Namespace.
- Added a bounded memory-backed `/tmp` volume required by Gunicorn with a read-only root filesystem.
- Closed the real Kubernetes `ApiClient` rather than generated API wrappers and disabled Gunicorn's unused writable control socket.
- Corrected integration-test impersonation groups, attached disposable curl probes, and surfaced kubectl diagnostics.
- Updated non-resource authorization checks for current kubectl syntax and eliminated probe-pod deletion races.
- Corrected the optional Cloudflare issuer to use API-token names and fields without the API-key-only account email.
- Made the local Kind runner use the Python interpreter selected by the Makefile instead of assuming a `python` executable is on `PATH`.
- Made release publication a downstream job of the successful `main` CI run, eliminating privileged `workflow_run` checkout while retaining exact-revision verification.
- Removed the unused manifest-path argument from the integration renderer so CI cannot redirect it to an arbitrary file.
- Initialized Flask CSRF protection so any future state-changing endpoint is protected by default; the current public OIDC endpoints remain read-only.
- Added a portable, hashed dependency lock and restricted CI and image dependency installation to published wheels.
- Made the image and CI consume hashed requirements exported from `uv.lock` and removed redundant local-project dependency resolution.
- Bound the reflector ServiceAccount explicitly to Kubernetes' OIDC discovery ClusterRole instead of relying on the cluster-wide default binding.

## [1.0.0] - 2026-07-30

### Added

- Full CI/CD pipeline with linting, type checking, branch-coverage reporting, and SonarCloud analysis.
- Unit test suite covering all application endpoints, error paths, rate limiting, User-Agent filtering, Kubernetes client configuration, and Gunicorn configuration with 95% branch coverage.
- Kubernetes integration tests using Kind to validate in-cluster OIDC discovery and JWKS reflection end-to-end.
- Automated release workflow with SBOM generation, provenance attestations, vulnerability scanning, and Cosign image signing.
- Security scanning workflow with CodeQL, Snyk, pip-audit, Semgrep, and SBOM/Grype analysis.
- Scheduled security rebuild workflow for daily base-image patching.
- Nightly Chainguard Python version monitoring with automated PR generation.
- Main-to-develop branch synchronization workflow.
- Dependabot configuration with grouped production and development dependency updates targeting `develop`.
- `pyproject.toml` as single source of truth for project version, dependencies, and tooling configuration.
- `tox.ini` for reproducible local and CI test execution with coverage gate.
- `Makefile` with standard development targets.

### Changed

- Migrated container base image from `python:3.12-slim-trixie` to Chainguard Python for reduced CVE surface and daily security updates.
- Container now runs as non-root UID 65532 (Chainguard default) with shell-independent Dockerfile.
- Canonical image registry changed to `ghcr.io/djr747/kube-oidc-issuer-reflector`.
- Replaced monolithic Docker build workflow with separated CI, release, security, and maintenance workflows.
- Pin all GitHub Actions to immutable commit SHAs.

### Fixed

- Readiness probe now verifies Kubernetes API connectivity and OIDC endpoint accessibility rather than always returning 200.
- Liveness probe no longer attempts Kubernetes API calls that could cause unnecessary pod restarts during transient control-plane issues.
