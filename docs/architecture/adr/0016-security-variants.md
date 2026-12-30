# ADR 0016: Plan Orbit Security variants above the Core baseline

- Status: Superseded by [ADR 0017](0017-single-security-package.md)
- Date: 2026-10-04

## Context

Orbit Core includes opt-in static-user Basic Auth and provider-neutral identity and authorization
contracts. At the time of this proposal, the optional Orbit Security package provided
provider-neutral HTTP rate-limit middleware. Proposed Basic and Professional variants had no bounded
capability definitions; describing the policy package as a complete security suite would overstate
its scope.

## Decision

Keep Core's Basic Auth and provider-neutral security contracts in Core. Treat separate Basic and
Professional policy variants as unapproved proposals above that baseline; they must not replace or
duplicate Core's built-in authentication. Advanced identity providers and vendor integrations stay
separately installable.

This ADR records ownership direction, not a product roadmap or distribution topology. Accepted
ADR 0017 supersedes the variant proposal with one optional policy package.

## Alternatives considered

- Move Core Basic Auth into an optional package: rejected because the baseline must remain useful
  without installing an add-on.
- Treat rate-limit middleware as a complete Basic or Professional security variant:
  rejected because it provides request throttling only.
- Bundle provider-specific identity integrations in Core: rejected because they are optional and
  have independent provider dependencies, credentials, transport, and failure behavior.

## Consequences

- Core continues to provide opt-in Basic Auth without another distribution or default credentials.
- The superseded variants are not part of the accepted product scope.
- JWT verification remains in `orbit-jwt`; future OAuth/OIDC and vendor integrations remain
  optional packages.

## Evidence

- Core's public authentication and authorization contracts
- [Core and plugin ownership](../core-and-plugin-ownership.md)
- [Security model](../../security/overview.md)
