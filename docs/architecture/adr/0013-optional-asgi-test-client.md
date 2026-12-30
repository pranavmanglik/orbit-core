# ADR 0013: Keep the ASGI test client in an optional package

- Status: Accepted
- Date: 2026-10-04

## Context

Core shipped an in-process ASGI test harness used by Orbit's tests and plugin suites. It does not
participate in application runtime, but it was included in every Core installation. Extracting it
also exposed that the harness relied on Core's internal ASGI message aliases and request limits,
which are useful stable contracts for middleware and tooling integrations.

## Decision

Move TestClient and TestResponse to the separately installable orbit-testing distribution, imported
as orbit_testing. Keep the harness based on Core's native ASGI pipeline; do not add a second web
framework or network client. Promote Headers, ASGI message/callable aliases, and the path-byte bound
to orbit.asgi so the external package can use public contracts rather than private Core modules.
Core uses the test client only in its development and test environments; the runtime package
does not include test utilities by default.

## Consequences

- Applications and plugin authors that want the in-process harness install orbit-testing
  explicitly and import from orbit_testing.
- Core runtime users do not install test utilities unless selected; Core does not re-export a
  compatibility shim from orbit.testing.
- The Core ASGI public API gains typed protocol aliases and a validated header type used at the
  framework boundary.

## Evidence

- Orbit Testing client contract coverage
- Core public API and packaging-boundary tests
- docs/runtime/asgi.md
- docs/development/README.md
