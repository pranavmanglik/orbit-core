# ADR 0014: Keep OpenAPI generation in Core

- Status: Accepted
- Date: 2026-10-04

## Context

Orbit Core owns its native ASGI router, typed route metadata, request validation, and HTTP runtime.
The router generates an OpenAPI 3.1 document, and the ASGI application serves that document at
`/openapi.json`. The ownership of these existing behaviors needs to be explicit.

## Decision

Keep OpenAPI generation from Core route contracts and the default `/openapi.json` endpoint in
Core. These are part of the framework's routing and application contract, not a third-party
documentation backend. A separately approved documentation integration may add rendered documentation or hosting, but it
must not replace or be required for Core's OpenAPI output.

## Alternatives considered

- Move generation and serving to an optional documentation integration: rejected because Core's own
  route contract should remain inspectable without an optional package, and this would make a foundational routing
  surface contingent on optional documentation tooling.
- Keep only the schema model in Core and require an optional plugin to serve it: rejected because
  the current built-in endpoint is part of the default native ASGI runtime and has no external
  provider dependency.

## Consequences

- Core continues to expose `Router.openapi()` and serves `/openapi.json` by default.
- Core retains responsibility for validating route metadata and producing a deterministic schema.
- Optional documentation tooling remains outside Core and must be implemented before it is claimed.
- This decision does not add a web framework or another runtime dependency.

## Evidence

- The public routing contract and operational runtime documentation
- [Core and plugin ownership](../core-and-plugin-ownership.md)
