# ADR 0018: Single owner for the Orbit CLI executable

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Both `orbit-core` and `orbit-cli` declared a console script named `orbit`. The CLI distribution
depends on Core and extends Core's registered Typer commands with an interactive control room.
The default `orbit-kit` distribution installs both packages. Two distributions claiming the same
generated executable makes install and uninstall behavior depend on package ordering and can leave
the command pointing at a removed package.

The framework still needs one scriptable command surface that delegates to Core's contracts, and
the combined developer experience should continue to provide the `orbit` command and interactive
control room.

## Decision

`orbit-cli` is the sole distribution that publishes the `orbit` console script. It composes the
scriptable commands registered by Core and owns the terminal presentation, including the
interactive control room. `orbit-core` keeps its callable command operations for reuse and direct
testing, but does not publish a console script. `orbit-kit` continues to install both distributions
and therefore receives exactly one `orbit` executable.

## Consequences

- Installing Core and CLI together has one owner for the generated command and no installer-order
  collision.
- Applications that install `orbit-core` alone must install `orbit-cli` to use the `orbit` command;
  the default `orbit-kit` distribution already includes it.
- Core's in-process command operations remain available for direct tests and reuse by `orbit-cli`.
- Core's built-wheel validation checks that it does not publish a console entry point. CLI's
  package validation continues to require exactly one `orbit = orbit_cli.app:app` entry point.
- This is a documented pre-1.0 packaging behavior change. The framework import API and command
  behavior are unchanged; only ownership of the installed executable changes.

## Validation

The Core package-boundary test builds a wheel and asserts that it contains no entry-point metadata.
The CLI archive checker validates its single `orbit` entry point. The combined packages should be
installed together in a clean environment as part of the package integration check.
