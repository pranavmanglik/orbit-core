# Core release readiness

Orbit Core can be called stable only after maintainers review the exact release candidate and
confirm the evidence below. Core stability covers its orchestration contracts; it does not certify
provider plugins, deployment environments, or the wider Orbit ecosystem.

## Engineering evidence

- Public APIs, lifecycle rules, error behavior, ownership, and compatibility expectations are
  documented and reviewed.
- Core's bounded responsibilities are maintained. Optional databases, identity providers, brokers,
  cloud clients, and telemetry exporters remain separate integrations, except for the documented
  local baselines.
- Supported Python versions pass the full behavioral suite, strict typing, lint, formatting, and
  package integrity checks on the release candidate.
- Regression coverage exercises relevant failure behavior, including cancellation, timeouts,
  partial startup, cleanup, concurrency, malformed input, and redaction.
- Dependency metadata, lockfiles, license notices, CI permissions, security scans, and release
  workflows are reviewed for the candidate.

## Hosted and operational evidence

- Required CI and security workflows report success for the exact commit. Repository protections,
  code-owner access, and required checks are confirmed on GitHub.
- Deployment checks cover the selected host and proxy under representative traffic, slow clients,
  upstream failures, cancellation, and worker replacement. Local tests do not establish deployed
  behavior.
- Provider-specific behavior is verified by the owning integration against its documented service
  and configuration. Core does not certify those integrations.
- Release artifacts are inspected, checksummed, inventoried, signed, and accompanied by verified
  build provenance. Publication and rollback follow the repository's release policy.

## Reporting

State which commit and runtime versions each result covers. Distinguish automated CI from local
checks and deployment evidence. Do not describe a release as stable while a required check or
owner decision remains open.
