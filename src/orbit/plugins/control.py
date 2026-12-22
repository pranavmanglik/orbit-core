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
"""Bounded, presentation-neutral actions contributed by explicitly registered plugins."""

from __future__ import annotations

import inspect
import re
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StrictStr,
    field_validator,
    model_validator,
)

_PLUGIN_NAME = re.compile(r"^orbit-[a-z][a-z0-9-]{0,62}$")
_ACTION_ID = re.compile(r"^[a-z][a-z0-9-]{0,62}$")
_MAX_ACTIONS_PER_PLUGIN = 128
_MAX_ACTIONS_PER_APPLICATION = 2_048
_MAX_INPUTS_PER_ACTION = 32
_MAX_RESULT_DETAILS = 20


def _has_control_characters(value: str) -> bool:
    """Return whether text contains terminal or log control characters."""
    return any(ord(character) < 32 or ord(character) == 127 for character in value)


class ControlInput(BaseModel):
    """Describe one bounded primitive value requested by a plugin control action."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True, validate_default=True)

    id: StrictStr = Field(min_length=1, max_length=63, pattern=r"^[a-z][a-z0-9-]{0,62}$")
    label: StrictStr = Field(min_length=1, max_length=100)
    kind: Literal["text", "integer", "boolean", "choice", "secret"] = "text"
    description: StrictStr = Field(default="", max_length=500)
    required: StrictBool = True
    default: object | None = None
    choices: tuple[StrictStr, ...] = Field(default=(), max_length=32)
    max_length: StrictInt = Field(default=255, ge=1, le=4_096)

    @model_validator(mode="after")
    def validate_input_definition(self) -> ControlInput:
        """Keep defaults and choices consistent with the declared primitive input kind."""
        if _has_control_characters(self.label) or _has_control_characters(self.description):
            raise ValueError("Control input labels and descriptions must be printable text.")
        if self.kind == "choice":
            if not self.choices or len(self.choices) != len(set(self.choices)):
                raise ValueError("Choice inputs require a bounded set of unique choices.")
            if any(
                not choice or len(choice) > 100 or _has_control_characters(choice)
                for choice in self.choices
            ):
                raise ValueError("Choice values must be bounded printable text.")
        elif self.choices:
            raise ValueError("Only choice inputs may declare choices.")

        if self.default is None:
            return self
        if self.kind in {"text", "secret"}:
            if not isinstance(self.default, str) or len(self.default) > self.max_length:
                raise ValueError("Text input defaults must fit the declared length bound.")
            if _has_control_characters(self.default):
                raise ValueError("Text input defaults must be printable text.")
        elif self.kind == "integer":
            if isinstance(self.default, bool) or not isinstance(self.default, int):
                raise ValueError("Integer input defaults must be integers.")
            if len(str(abs(self.default))) > 30:
                raise ValueError("Integer input defaults exceed the supported range.")
        elif self.kind == "boolean":
            if not isinstance(self.default, bool):
                raise ValueError("Boolean input defaults must be booleans.")
        elif self.default not in self.choices:
            raise ValueError("Choice input defaults must match one of the declared choices.")
        return self


class ControlResult(BaseModel):
    """Return a small, non-sensitive summary from a plugin control action."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True, validate_default=True)

    summary: StrictStr = Field(min_length=1, max_length=300)
    details: tuple[StrictStr, ...] = Field(default=(), max_length=_MAX_RESULT_DETAILS)
    succeeded: StrictBool = True

    @model_validator(mode="after")
    def validate_result_text(self) -> ControlResult:
        """Prevent unbounded or terminal-control output from entering the operator UI."""
        values = (self.summary, *self.details)
        if any(not value or len(value) > 500 or _has_control_characters(value) for value in values):
            raise ValueError("Control action result text must be bounded and printable.")
        return self


ControlHandler = Callable[[Mapping[str, object]], Awaitable[ControlResult | None]]


class ControlAction(BaseModel):
    """Declare an asynchronous plugin operation for a local operator interface.

    The destructive flag requests an additional user-interface confirmation; it does not
    authorize the operation. Handlers must still enforce provider permissions and policy.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True, validate_default=True)

    id: StrictStr = Field(min_length=1, max_length=63)
    title: StrictStr = Field(min_length=1, max_length=100)
    description: StrictStr = Field(min_length=1, max_length=500)
    handler: ControlHandler
    inputs: tuple[ControlInput, ...] = Field(default=(), max_length=_MAX_INPUTS_PER_ACTION)
    destructive: StrictBool = False

    @field_validator("id")
    @classmethod
    def validate_action_id(cls, value: str) -> str:
        """Require an action identifier that is safe and stable in local UI keys."""
        if _ACTION_ID.fullmatch(value) is None:
            raise ValueError("Control action IDs must use lowercase kebab-case identifiers.")
        return value

    @model_validator(mode="after")
    def validate_action_definition(self) -> ControlAction:
        """Require printable labels and an async handler before exposing an action."""
        if _has_control_characters(self.title) or _has_control_characters(self.description):
            raise ValueError("Control action title and description must be printable text.")
        if not inspect.iscoroutinefunction(self.handler):
            raise TypeError("Control action handlers must be async callables.")
        input_ids = tuple(item.id for item in self.inputs)
        if len(input_ids) != len(set(input_ids)):
            raise ValueError("Control action input IDs must be unique.")
        return self


@dataclass(frozen=True, slots=True)
class RegisteredControlAction:
    """Bind an immutable plugin action declaration to its validated plugin identity."""

    plugin_name: str
    action: ControlAction

    @property
    def key(self) -> str:
        """Return the stable plugin/action identifier used by local operator interfaces."""
        return f"{self.plugin_name}/{self.action.id}"


class ControlActionRegistry:
    """Store bounded control actions from plugins registered by the application."""

    def __init__(self) -> None:
        self._actions: list[RegisteredControlAction] = []
        self._plugins: set[str] = set()

    @property
    def actions(self) -> tuple[RegisteredControlAction, ...]:
        """Return registered actions in deterministic plugin and declaration order."""
        return tuple(self._actions)

    def register(self, plugin_name: str, actions: tuple[ControlAction, ...]) -> None:
        """Validate and atomically register one plugin's declared control actions."""
        prepared = self._prepare(plugin_name, actions)
        self._commit(prepared)

    def _prepare(
        self, plugin_name: str, actions: tuple[ControlAction, ...]
    ) -> tuple[RegisteredControlAction, ...]:
        """Validate a complete action batch without changing registry state."""
        if not isinstance(plugin_name, str) or _PLUGIN_NAME.fullmatch(plugin_name) is None:
            raise ValueError("Control actions require a valid Orbit plugin name.")
        if not isinstance(actions, tuple) or len(actions) > _MAX_ACTIONS_PER_PLUGIN:
            raise TypeError("Control actions must be declared in a bounded tuple.")
        if plugin_name in self._plugins:
            raise ValueError("Duplicate plugin control action registration.")
        if any(not isinstance(action, ControlAction) for action in actions):
            raise TypeError("Plugin control actions must be ControlAction instances.")
        if len(self._actions) + len(actions) > _MAX_ACTIONS_PER_APPLICATION:
            raise ValueError("Application control action capacity reached.")
        existing = {registered.key for registered in self._actions}
        keys = tuple(f"{plugin_name}/{action.id}" for action in actions)
        if len(keys) != len(set(keys)) or existing.intersection(keys):
            raise ValueError("Duplicate plugin control action registration.")
        return tuple(RegisteredControlAction(plugin_name, action) for action in actions)

    def _commit(self, prepared: tuple[RegisteredControlAction, ...]) -> None:
        """Commit one prepared batch without exposing partially validated declarations."""
        if not isinstance(prepared, tuple) or any(
            not isinstance(item, RegisteredControlAction) for item in prepared
        ):
            raise TypeError("Prepared control actions must be a bounded tuple.")
        if prepared:
            plugin_names = {item.plugin_name for item in prepared}
            if len(plugin_names) != 1 or plugin_names.intersection(self._plugins):
                raise ValueError("Duplicate plugin control action registration.")
            self._plugins.update(plugin_names)
            self._actions.extend(prepared)


__all__ = [
    "ControlAction",
    "ControlActionRegistry",
    "ControlHandler",
    "ControlInput",
    "ControlResult",
    "RegisteredControlAction",
]
