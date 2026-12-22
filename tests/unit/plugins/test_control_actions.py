# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Bounded plugin control actions remain safe, atomic Core composition contracts."""

import pytest
from pydantic import ValidationError

from orbit import Application, ApplicationConfig
from orbit.plugins import ControlAction, ControlActionRegistry, ControlInput, ControlResult, Plugin
from orbit.plugins.metadata import PluginMetadata


async def _handler(values: object) -> ControlResult:
    """Return a local safe result for contract tests."""
    return ControlResult(summary="Ready")


def test_control_action_contract_validates_inputs_and_result() -> None:
    """Typed inputs and summaries are immutable and constrained before UI rendering."""
    action = ControlAction(
        id="inspect",
        title="Inspect provider",
        description="Check provider status.",
        handler=_handler,
        inputs=(
            ControlInput(id="region", label="Region", kind="choice", choices=("west", "east")),
            ControlInput(id="token", label="Credential", kind="secret", required=False),
        ),
    )
    result = ControlResult(summary="Ready", details=("status: available",))

    assert action.inputs[0].choices == ("west", "east")
    assert action.inputs[1].kind == "secret"
    assert result.succeeded is True
    with pytest.raises((AttributeError, TypeError, ValidationError)):
        action.destructive = True  # type: ignore[misc]


@pytest.mark.parametrize(
    "action_id,title,handler,destructive,error_type,error_text",
    [
        ("Not Valid", "Title", _handler, False, ValidationError, "action IDs"),
        ("valid", "bad\nname", _handler, False, ValidationError, "printable text"),
        ("valid", "Title", lambda values: None, False, TypeError, "async callables"),
        ("valid", "Title", _handler, 1, ValidationError, "valid boolean"),
    ],
)
def test_control_action_rejects_invalid_metadata_and_handlers(
    action_id: str,
    title: str,
    handler: object,
    destructive: object,
    error_type: type[Exception],
    error_text: str,
) -> None:
    """Invalid identifiers, terminal text, handlers, and flags fail at construction."""
    with pytest.raises(error_type, match=error_text):
        ControlAction(
            id=action_id,
            title=title,
            description="Action description.",
            handler=handler,  # type: ignore[arg-type]
            destructive=destructive,  # type: ignore[arg-type]
        )


def test_action_registry_rejects_invalid_batches_without_partial_registration() -> None:
    """A malformed or duplicate declaration leaves the visible action set unchanged."""
    registry = ControlActionRegistry()
    action = ControlAction(
        id="inspect", title="Inspect", description="Read status.", handler=_handler
    )

    with pytest.raises(ValueError, match="Duplicate plugin control action"):
        registry.register("orbit-example", (action, action))
    assert registry.actions == ()
    registry.register("orbit-example", (action,))
    with pytest.raises(ValueError, match="Duplicate plugin control action"):
        registry.register("orbit-example", (action,))
    with pytest.raises(ValueError, match="valid Orbit plugin name"):
        registry.register("invalid", ())
    with pytest.raises(TypeError, match="bounded tuple"):
        registry.register("orbit-other", [])  # type: ignore[arg-type]
    assert len(registry.actions) == 1


def test_application_registers_control_actions_with_their_plugin_identity() -> None:
    """Actions become available only as part of explicit Core plugin registration."""

    class ActionPlugin(Plugin):
        metadata = PluginMetadata(name="orbit-example", version="1.0.0")
        control_actions = (
            ControlAction(
                id="inspect", title="Inspect", description="Read status.", handler=_handler
            ),
        )

    app = Application(ApplicationConfig(name="control-actions"))
    app.register_plugin(ActionPlugin())

    registered = app.control_actions.actions
    assert len(registered) == 1
    assert registered[0].plugin_name == "orbit-example"
    assert registered[0].key == "orbit-example/inspect"


def test_invalid_plugin_actions_do_not_partially_register_the_plugin() -> None:
    """Core validates the full action batch before mutating either registry."""

    class InvalidActionPlugin(Plugin):
        metadata = PluginMetadata(name="orbit-invalid", version="1.0.0")
        control_actions = (object(),)  # type: ignore[assignment]

    app = Application(ApplicationConfig(name="control-actions"))
    with pytest.raises(TypeError, match="ControlAction instances"):
        app.register_plugin(InvalidActionPlugin())

    assert app.plugins.plugins == ()
    assert app.control_actions.actions == ()
