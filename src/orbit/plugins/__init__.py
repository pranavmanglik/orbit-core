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
"""Plugin contracts, metadata, discovery, and registry."""

from orbit.plugins.contracts import PluginContract
from orbit.plugins.control import (
    ControlAction,
    ControlActionRegistry,
    ControlHandler,
    ControlInput,
    ControlResult,
    RegisteredControlAction,
)
from orbit.plugins.loader import discover_plugins
from orbit.plugins.metadata import CORE_API_VERSION, PluginMetadata
from orbit.plugins.plugin import Plugin
from orbit.plugins.registry import PluginRegistry

__all__ = [
    "CORE_API_VERSION",
    "ControlAction",
    "ControlActionRegistry",
    "ControlHandler",
    "ControlInput",
    "ControlResult",
    "Plugin",
    "PluginContract",
    "PluginMetadata",
    "PluginRegistry",
    "RegisteredControlAction",
    "discover_plugins",
]
