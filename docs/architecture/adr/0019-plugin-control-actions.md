# ADR 0019: Core plugin control actions for the CLI

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

The separate CLI needs a safe way to present operations contributed by explicitly composed
plugins. Keeping UI-specific action declarations in the CLI would force plugins to depend on that
terminal package or cause each frontend to define its own action schema. The CLI currently expects
Core to provide this contract, but the contract was missing from Core, so the CLI package could
not be imported against the supported Core release.

## Decision

Core defines immutable Pydantic models for `ControlInput`, `ControlAction`, and `ControlResult`,
plus a bounded `ControlActionRegistry` that binds declarations to the validated plugin name.
Plugins may declare a tuple of actions before registration. `Application.register_plugin` validates
the complete batch and records it with the application. The CLI reads these declarations and owns
all presentation and interaction.

The action contract is presentation-neutral and does not add provider APIs to Core. Its `destructive`
flag requests a confirmation in a UI; it is not authorization. Plugin handlers remain responsible
for provider authorization, policy checks, validation, and safe result summaries.

## Consequences

- CLI and other future local operator interfaces can share one typed action contract without
  depending on one another.
- Plugin declarations are validated before becoming visible, and invalid batches do not partially
  register the plugin.
- Disabled plugins may retain their declarations in the application registry, but an operator UI
  must not offer their actions while the plugin is disabled.
- The action metadata and result text are bounded and printable. Secret input is masked by the CLI,
  but the value still exists in the local process and must not be logged or returned in summaries.
- This adds public names under `orbit.plugins`; they are included in the Core API export manifest.
  The Python plugin API remains pre-release and versioned by `CORE_API_VERSION`.

## Validation

Core tests cover model validation, atomic registration, and application ownership. CLI functional
tests exercise action discovery, typed prompts, destructive confirmation, disabled plugins, and
sanitized handler failures. Package integration checks ensure that the CLI installs against Core's
public contract.
