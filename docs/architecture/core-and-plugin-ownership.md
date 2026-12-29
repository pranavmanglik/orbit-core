# Core and plugin ownership

Orbit Core owns application orchestration and the contracts needed to compose an application.
Optional capabilities and provider integrations remain separate packages so applications can choose
the dependencies and services they need.

## Core responsibilities

Core owns:

- Application and service lifecycle, dependency injection, configuration, and plugin composition.
- The native ASGI runtime, routing, request and response handling, health endpoints, and the
  authenticated Admin foundation.
- Provider-neutral contracts for authentication, SQL access, events, telemetry, secrets, and
  lifecycle integration.
- Narrow in-process implementations used as application baselines, including SQLite, the event
  bus, state storage, diagnostic snapshots, and the local rate limiter.

Core does not own vendor SDKs, cloud credentials, broker clients, external telemetry exporters, or
provider-specific retry and error behavior. Its in-process implementations do not imply durable,
distributed, or externally hosted behavior.

## Optional capability and provider layers

An optional capability defines an application-facing interface and its shared data types. A provider
adapter implements that interface and owns the provider SDK, connection configuration, credentials,
provider errors, and resource lifecycle. For SQL, the layering is:

```text
Application
└── Core orchestration and SQL contract
    └── SQL capability and repository interfaces
        └── PostgreSQL adapter and asyncpg lifecycle
```

Core does not scan installed packages or load arbitrary providers. Applications select and register
trusted integrations explicitly. Adapters should depend on the smallest public contracts they
implement and should not require Core to depend on their provider SDKs.

## Security boundaries

Core provides provider-neutral identity and authorization contracts and an opt-in Basic Auth
baseline. Optional packages may implement JWT verification, OAuth/OIDC flows, or other identity
integrations. Core's rate limiter is process-local; shared quotas require a separate distributed
service or adapter. Route authorization fails closed when no authorizer is configured.

Secrets stay with the integration that uses them. Core exposes secret references and redacted values
but does not provide a remote secrets backend. Provider packages document their own credential
sources, authorization requirements, and handling of sensitive error details.

## Compatibility and verification

Changes to a shared Core contract require identifying its implementations and consumers, reviewing
compatibility, updating coordinated packages, and adding regression cases for the affected behavior.
Each provider adapter owns tests for its request mapping, error handling, cancellation, and resource
cleanup. Fake clients can isolate those deterministic boundaries; they do not establish that a
provider service, credentials, network path, or deployment behaves as expected. Provider-backed
checks and operational requirements belong in the adapter's documentation.

See the [plugin contract](../concepts/plugins.md), [API stability policy](../development/api-stability.md),
and the relevant provider package documentation for implementation details.
